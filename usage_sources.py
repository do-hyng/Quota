"""Read account quota without sending prompts or logging login credentials."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from claude_auth import ClaudeAuthError, access_token as claude_access_token, credential_version

PROFILE = Path(os.environ.get('USERPROFILE', str(Path.home())))
LOCAL = Path(os.environ.get('LOCALAPPDATA') or PROFILE / 'AppData/Local')
BASE = LOCAL / 'Quota'
POLL_SECONDS = 300
GEMINI_REFRESH_MARGIN = 90
GEMINI_API = 'https://daily-cloudcode-pa.googleapis.com/v1internal'


@dataclass
class WindowQuota:
    remaining: float | None = None
    resets_at: float | None = None
    note: str = '별도 표시 없음'


@dataclass
class Usage:
    provider: str
    windows: dict[str, WindowQuota] = field(default_factory=dict)
    checked_at: float = 0
    error: str = ''
    retry_after: int = 0
    credential_version: int = 0

    def to_dict(self):
        return asdict(self)


class UsageError(Exception):
    def __init__(self, message: str, retry_after: int = 0, status: int = 0, credential_version: int = 0):
        super().__init__(message)
        self.retry_after = retry_after
        self.status = status
        self.credential_version = credential_version


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def timestamp(value):
    if isinstance(value, (int, float)) and math.isfinite(value):
        return float(value)
    if isinstance(value, str) and value:
        try:
            parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
            return parsed.replace(tzinfo=parsed.tzinfo or timezone.utc).timestamp()
        except ValueError:
            pass
    return None


def percent(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return max(0.0, min(100.0, float(value))) if math.isfinite(value) else None


def request_json(url: str, headers: dict, body: dict | None = None):
    headers = {**headers, 'Accept': 'application/json'}
    payload = None
    if body is not None:
        headers['Content-Type'] = 'application/json'
        payload = json.dumps(body).encode('utf-8')
    try:
        with build_opener(NoRedirect()).open(Request(url, headers=headers, data=payload), timeout=20) as response:
            return json.load(response)
    except HTTPError as error:
        if error.code == 401:
            raise UsageError('CLI 로그인 갱신 필요', status=401) from None
        if error.code == 403:
            raise UsageError('계정 조회 권한 확인') from None
        if error.code == 429:
            retry = error.headers.get('Retry-After', '')
            seconds = int(retry) if retry.isdigit() else 900
            raise UsageError('잠시 후 다시 조회', max(300, seconds)) from None
        raise UsageError(f'조회 오류 · HTTP {error.code}') from None
    except (URLError, TimeoutError, OSError):
        raise UsageError('연결 확인 필요') from None
    except (ValueError, TypeError):
        raise UsageError('응답 형식 확인 필요') from None


def quota_window(used, reset, now):
    used = percent(used)
    if used is None:
        return WindowQuota(note='수치 제공 안 됨')
    return WindowQuota(100 - used, timestamp(reset), '')


def parse_codex(data: dict, now: float | None = None) -> Usage:
    now = time.time() if now is None else now
    limits = data.get('rate_limit')
    if not isinstance(limits, dict):
        raise UsageError('구독 한도 응답 없음')
    result = Usage('codex', {'5h': WindowQuota(), 'weekly': WindowQuota()}, now)
    for key in ('primary_window', 'secondary_window'):
        window = limits.get(key)
        if not isinstance(window, dict):
            continue
        # Some plans return only a weekly primary window. Position is not duration.
        seconds = window.get('limit_window_seconds')
        period = {18000: '5h', 604800: 'weekly'}.get(seconds)
        if period is None:
            continue
        reset = window.get('reset_at')
        if reset is None and isinstance(window.get('reset_after_seconds'), (int, float)):
            reset = now + window['reset_after_seconds']
        result.windows[period] = quota_window(window.get('used_percent'), reset, now)
    return result


def fetch_codex() -> Usage:
    auth = read_json(Path(os.environ.get('CODEX_HOME') or PROFILE / '.codex') / 'auth.json')
    tokens = auth.get('tokens') or {}
    access = tokens.get('access_token')
    account = tokens.get('account_id')
    if not access or not account:
        raise UsageError('Codex 계정 로그인 필요')
    data = request_json('https://chatgpt.com/backend-api/wham/usage', {
        'Authorization': 'Bearer ' + access,
        'ChatGPT-Account-Id': account,
        'User-Agent': 'codex-quota-widget/1.0',
    })
    return parse_codex(data)


def parse_claude(data: dict, now: float | None = None) -> Usage:
    now = time.time() if now is None else now
    if not any(key in data for key in ('five_hour', 'seven_day')):
        raise UsageError('구독 한도 응답 없음')
    result = Usage('claude', {'5h': WindowQuota(), 'weekly': WindowQuota()}, now)
    for source, period in (('five_hour', '5h'), ('seven_day', 'weekly')):
        window = data.get(source)
        if isinstance(window, dict):
            result.windows[period] = quota_window(window.get('utilization'), window.get('resets_at'), now)
            if window.get('locked_reason'):
                result.windows[period].note = '이용 제한 · CLI에서 확인'
    return result


def fetch_claude() -> Usage:
    version = credential_version()
    try:
        for attempt in range(2):
            access = claude_access_token(force=attempt > 0)
            version = credential_version()
            try:
                data = request_json('https://api.anthropic.com/api/oauth/usage', {
                    'Authorization': 'Bearer ' + access,
                    'anthropic-beta': 'oauth-2025-04-20',
                    'User-Agent': 'claude-code-quota-widget/1.0',
                })
                result = parse_claude(data)
                result.credential_version = version
                return result
            except UsageError as error:
                if error.status != 401 or attempt:
                    raise
    except ClaudeAuthError as error:
        raise UsageError(str(error), error.retry_after, credential_version=credential_version()) from None
    except UsageError as error:
        error.credential_version = version
        raise


def parse_antigravity(data: dict, now: float | None = None) -> Usage:
    now = time.time() if now is None else now
    # The Google summary uses camelCase, while agy wraps snake_case fields.
    cli = 'command' in data
    summary = data['command'].get('data', {}) if cli else data
    groups = summary.get('groups', [])
    id_key, fraction_key, reset_key = (('id', 'remaining_fraction', 'reset_time') if cli
                                       else ('bucketId', 'remainingFraction', 'resetTime'))
    result = Usage('gemini', {'5h': WindowQuota(), 'weekly': WindowQuota()}, now)
    found = False
    for group in groups:
        for bucket in group.get('buckets', []):
            # Only the Gemini pool belongs to 젬, never the Claude/GPT pool in agy.
            period = {'gemini-5h': '5h', 'gemini-weekly': 'weekly'}.get(bucket.get(id_key))
            if period is None:
                continue
            found = True
            fraction = bucket.get(fraction_key)
            if isinstance(fraction, (int, float)) and not isinstance(fraction, bool):
                remaining = percent(fraction * 100)
            else:
                remaining = None
            result.windows[period] = WindowQuota(remaining, timestamp(bucket.get(reset_key)),
                                                 '' if remaining is not None else '수치 제공 안 됨')
    if not found:
        raise UsageError('Gemini 한도 응답 없음')
    return result


def gemini_record():
    """Read Antigravity's current Windows login, including pre-unified installs."""
    try:
        import pywintypes
        import win32cred
    except ImportError:
        raise UsageError('Windows 자격 증명 모듈 확인 필요', POLL_SECONDS) from None
    for target in ('gemini:antigravity-unified', 'gemini:antigravity'):
        try:
            return win32cred.CredRead(target, win32cred.CRED_TYPE_GENERIC, 0)
        except pywintypes.error as error:
            if error.winerror != 1168:  # ERROR_NOT_FOUND
                raise UsageError('Antigravity 로그인 읽기 실패', POLL_SECONDS) from None
    return None


def gemini_credential_version() -> int | None:
    # Cache the write time only. A temporary read error is not a logout.
    try:
        record = gemini_record()
        return int(record['LastWritten'].timestamp() * 1_000_000) if record else 0
    except (UsageError, KeyError, AttributeError, OSError, TypeError, ValueError, OverflowError):
        return None


def gemini_login() -> tuple[str, float]:
    record = gemini_record()
    if not record:
        raise UsageError('Antigravity 로그인 확인', POLL_SECONDS)
    try:
        token = json.loads(record['CredentialBlob'])['token']
        access, expiry = token.get('access_token'), timestamp(token.get('expiry'))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise UsageError('Antigravity 로그인 확인', POLL_SECONDS) from None
    if not isinstance(access, str) or not access or not expiry:
        raise UsageError('Antigravity 로그인 확인', POLL_SECONDS)
    return access, expiry


def fetch_gemini_summary(access: str) -> Usage:
    headers = {'Authorization': 'Bearer ' + access,
               'User-Agent': 'antigravity/hub/2.25.0 windows/amd64 quota-widget/1.0'}
    info = request_json(GEMINI_API + ':loadCodeAssist', headers, {'metadata': {'ideType': 'ANTIGRAVITY'}})
    project = info.get('cloudaicompanionProject')
    if isinstance(project, dict):
        project = project.get('id')
    if not isinstance(project, str) or not project:
        # Some signed-in accounts have quota but no Code Assist project.
        return fetch_gemini_cli()
    data = request_json(GEMINI_API + ':retrieveUserQuotaSummary', headers, {'project': project})
    return parse_antigravity(data)


def fetch_antigravity() -> Usage:
    access, expiry = gemini_login()
    if expiry > time.time() + GEMINI_REFRESH_MARGIN:
        try:
            return fetch_gemini_summary(access)
        except UsageError as error:
            if error.status != 401:
                raise
    # Only agy manages renewal. Its usage reply also supplies this poll's quotas.
    result = fetch_gemini_cli()
    result.credential_version = gemini_credential_version() or 0
    return result


def fetch_gemini_cli() -> Usage:
    executable = LOCAL / 'agy/bin/agy.exe'
    if not executable.is_file():
        raise UsageError('Antigravity CLI 설치 필요')
    launch = {}
    if os.name == 'nt':
        # agy's updater starts its own console even when the parent is hidden.
        # Suppress the updater for this quota check only, never the normal CLI.
        launch['env'] = {**os.environ, 'AGY_CLI_DISABLE_AUTO_UPDATE': 'true'}
        launch['creationflags'] = subprocess.DETACHED_PROCESS
        launch['startupinfo'] = subprocess.STARTUPINFO(
            dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=subprocess.SW_HIDE)
    try:
        process = subprocess.run([str(executable), 'usage', '--json'], cwd=executable.parent,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 encoding='utf-8', errors='replace', timeout=45, **launch)
    except subprocess.TimeoutExpired:
        raise UsageError('조회 시간 초과', POLL_SECONDS) from None
    # agy emits a JSON envelope on one line; ignore any console notices.
    for line in reversed(process.stdout.splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict) and isinstance(data.get('command'), dict):
            return parse_antigravity(data)
    raise UsageError('Antigravity 로그인 확인', POLL_SECONDS)


FETCHERS = {'codex': fetch_codex, 'claude': fetch_claude, 'gemini': fetch_antigravity}


def fetch(provider: str) -> Usage:
    try:
        return FETCHERS[provider]()
    except UsageError as error:
        return Usage(provider, error=str(error), retry_after=error.retry_after,
                     credential_version=error.credential_version)
    except FileNotFoundError:
        return Usage(provider, error='CLI 로그인 필요')
    except PermissionError:
        return Usage(provider, error='로그인 파일 접근 확인')
    except (ValueError, KeyError, TypeError, AttributeError):
        return Usage(provider, error='응답 형식 확인 필요')
    except Exception:
        # Raw exceptions can contain request headers or account details.
        return Usage(provider, error='조회 실패 · 다시 시도')


def fetch_all(callback, providers=None):
    providers = tuple(FETCHERS) if providers is None else tuple(providers)
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix='quota') as pool:
        futures = {pool.submit(fetch, key): key for key in providers}
        for future in as_completed(futures):
            callback(future.result())


if __name__ == '__main__':
    fetch_all(lambda result: print(json.dumps(result.to_dict(), ensure_ascii=True)))
