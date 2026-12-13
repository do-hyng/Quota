"""Renew Claude's existing local login under Claude Code's own refresh locks."""
from __future__ import annotations

from contextlib import contextmanager
import ctypes
import json
import math
import os
from pathlib import Path
import tempfile
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


PROFILE = Path(os.environ.get('USERPROFILE', str(Path.home())))
CONFIG = Path(os.environ.get('CLAUDE_SECURESTORAGE_CONFIG_DIR') or
              os.environ.get('CLAUDE_CONFIG_DIR') or PROFILE / '.claude')
CREDENTIALS = CONFIG / '.credentials.json'
# Public OAuth client and issuer used by the installed Claude Code 2.1.345.
TOKEN_URL = 'https://platform.claude.com/v1/oauth/token'
CLIENT_ID = '9d1c250a-e61b-44d9-88ed-5944d1962f5e'
REFRESH_EARLY_SECONDS = 600


class ClaudeAuthError(Exception):
    def __init__(self, message, retry_after=60):
        super().__init__(message)
        self.retry_after = retry_after


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def credential_version():
    try:
        return CREDENTIALS.stat().st_mtime_ns
    except OSError:
        return 0


def read_credentials():
    try:
        data = json.loads(CREDENTIALS.read_text(encoding='utf-8-sig'))
        if not isinstance(data, dict) or not isinstance(data.get('claudeAiOauth'), dict):
            raise ValueError()
        return data
    except (OSError, ValueError):
        raise ClaudeAuthError('Claude Code 로그인 확인 필요', 300) from None


def fresh(oauth, now):
    expiry = oauth.get('expiresAt')
    return bool(oauth.get('accessToken')) and isinstance(expiry, (int, float)) and \
        math.isfinite(expiry) and expiry / 1000 > now + REFRESH_EARLY_SECONDS


def process_alive(pid):
    if not isinstance(pid, int) or pid <= 0:
        return True
    if os.name == 'nt':
        from ctypes import wintypes
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = kernel.OpenProcess(0x1000, False, pid)
        if handle:
            kernel.CloseHandle(handle)
            return True
        return ctypes.get_last_error() != 87  # ERROR_INVALID_PARAMETER: no such PID.
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def lock_identity(path):
    info = path.stat()
    return [info.st_dev, info.st_ino, getattr(info, 'st_birthtime_ns', 0)]


@contextmanager
def credential_locks():
    config = CREDENTIALS.parent.resolve()
    paths = [config / '.oauth_refresh.lock', config.with_name(config.name + '.lock'),
             config / '.storage-write.lock']
    held = []
    stopped = threading.Event()
    heartbeat = None

    def touch_locks():
        while not stopped.wait(5):
            for path, identity, _ in held:
                try:
                    if lock_identity(path) == identity:
                        os.utime(path, None)
                except OSError:
                    pass

    try:
        for path in paths:
            owner = path.with_name(path.name + '.limit-widget-owner.json')
            # Recover only locks created by a dead instance of this widget.
            # Never steal Claude Code's locks based on elapsed time alone.
            if owner.is_file():
                try:
                    record = json.loads(owner.read_text(encoding='utf-8'))
                    if not process_alive(record.get('pid')):
                        if path.is_dir() and lock_identity(path) == record.get('identity'):
                            path.rmdir()
                        owner.unlink()
                except (OSError, ValueError, AttributeError):
                    pass
            try:
                path.mkdir()
            except FileExistsError:
                raise ClaudeAuthError('Claude 인증 갱신 대기', 60) from None
            identity = lock_identity(path)
            held.append((path, identity, owner))
            owner.write_text(json.dumps({'pid': os.getpid(), 'identity': identity}), encoding='utf-8')
        heartbeat = threading.Thread(target=touch_locks, daemon=True, name='claude-auth-lock')
        heartbeat.start()
        yield
    finally:
        stopped.set()
        if heartbeat:
            heartbeat.join(timeout=1)
        for path, identity, owner in reversed(held):
            try:
                if lock_identity(path) == identity:
                    path.rmdir()
                    owner.unlink(missing_ok=True)
            except OSError:
                pass


def exchange_refresh_token(refresh_token):
    payload = json.dumps({'grant_type': 'refresh_token', 'refresh_token': refresh_token,
                          'client_id': CLIENT_ID}).encode('utf-8')
    request = Request(TOKEN_URL, data=payload, method='POST', headers={
        'Content-Type': 'application/json', 'Accept': 'application/json',
        'User-Agent': 'claude-code-quota-widget/1.0',
    })
    try:
        with build_opener(NoRedirect()).open(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as error:
        if error.code in (400, 401, 403):
            raise ClaudeAuthError('Claude 재로그인 필요', 300) from None
        if error.code == 429:
            delay = error.headers.get('Retry-After', '')
            raise ClaudeAuthError('Claude 인증 갱신 잠시 대기', max(60, int(delay) if delay.isdigit() else 900)) from None
        raise ClaudeAuthError('Claude 인증 서버 재시도 대기', 60) from None
    except (URLError, OSError, ValueError):
        raise ClaudeAuthError('Claude 인증 연결 재시도 대기', 60) from None


def write_credentials(data):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=CREDENTIALS.parent,
                                         prefix='.credentials.widget-', suffix='.tmp', delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, separators=(',', ':'))
            handle.flush()
            os.fsync(handle.fileno())
        if os.name == 'nt':
            # ReplaceFile preserves the existing credential file's Windows ACL.
            from ctypes import wintypes
            kernel = ctypes.WinDLL('kernel32', use_last_error=True)
            replace = kernel.ReplaceFileW
            replace.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.LPCWSTR,
                                wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p]
            replace.restype = wintypes.BOOL
            if not replace(str(CREDENTIALS), str(temporary), None, 0, None, None):
                raise OSError(ctypes.get_last_error(), 'Credential save failed')
        else:
            os.chmod(temporary, CREDENTIALS.stat().st_mode & 0o777)
            temporary.replace(CREDENTIALS)
    except OSError:
        raise ClaudeAuthError('Claude 인증 저장 확인 필요', 300) from None
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)


def access_token(force=False):
    initial = read_credentials()['claudeAiOauth']
    if not force and fresh(initial, time.time()):
        return initial['accessToken']
    with credential_locks():
        data = read_credentials()
        oauth = data['claudeAiOauth']
        if fresh(oauth, time.time()) and (not force or oauth != initial):
            return oauth['accessToken']
        refresh = oauth.get('refreshToken')
        if not isinstance(refresh, str) or not refresh:
            raise ClaudeAuthError('Claude 재로그인 필요', 300)
        response = exchange_refresh_token(refresh)
        token, seconds = response.get('access_token'), response.get('expires_in')
        renewed = response.get('refresh_token', refresh)
        if not isinstance(token, str) or not token or not isinstance(renewed, str) or not renewed or \
                not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or seconds <= 0:
            raise ClaudeAuthError('Claude 인증 갱신 응답 확인 필요', 300)
        latest = read_credentials()
        if latest['claudeAiOauth'] != oauth:
            # A non-cooperating client/login changed the account while we waited.
            if fresh(latest['claudeAiOauth'], time.time()):
                return latest['claudeAiOauth']['accessToken']
            raise ClaudeAuthError('Claude 로그인 변경 확인 중', 30)
        now_ms = int(time.time() * 1000)
        updated = {**oauth, 'accessToken': token, 'refreshToken': renewed,
                   'expiresAt': now_ms + int(seconds * 1000)}
        scope = response.get('scope')
        if isinstance(scope, str) and scope:
            updated['scopes'] = scope.split()
        refresh_seconds = response.get('refresh_token_expires_in')
        if isinstance(refresh_seconds, (int, float)) and math.isfinite(refresh_seconds) and refresh_seconds > 0:
            updated['refreshTokenExpiresAt'] = now_ms + int(refresh_seconds * 1000)
        latest['claudeAiOauth'] = updated
        write_credentials(latest)
        return token
