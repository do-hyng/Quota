"""Read only official CLI quota reports. No model requests or on-disk balances."""
from dataclasses import dataclass, field
from datetime import datetime
import hashlib
import json
import os
import re
import subprocess
import threading
import time

import claude_auth
from cli_process import BASE, MAX_OUTPUT, CheckError, Client, document

POLL_SECONDS = 300
_SESSION = os.urandom(32)


@dataclass(frozen=True)
class WindowQuota:
    remaining: float | None = None
    resets_at: float | None = None
    note: str = ''


@dataclass
class Usage:
    provider: str
    windows: dict[str, WindowQuota] = field(default_factory=dict)
    checked_at: float = 0
    error: str = ''
    identity: bytes | None = field(default=None, repr=False)


def identity(user, *scope):
    """An ephemeral equality check, valid only within this process."""
    if not isinstance(user, str) or not user.strip():
        return None
    values = [user.strip(), *(s if isinstance(s, str) else '' for s in scope)]
    return hashlib.blake2s(json.dumps(values).encode(), key=_SESSION).digest()


def percentage(n):
    if 0 < n < 1:
        return '<1%'
    if 99 < n < 100:
        return '>99%'
    return f'{n:.0f}%'


def timestamp(value):
    if isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value)
            if dt.tzinfo:
                value = dt.timestamp()
        except (ValueError, OverflowError, OSError):
            return None
    if type(value) in (int, float) and 0 <= value < 253370764800:
        return value
    return None


def report(provider, values, now):
    now = time.time() if now is None else now
    active = {k: WindowQuota(n, t) for k, (n, t) in values.items() if t is None or t > now}
    return Usage(provider, active, now)


def parse_codex(data, now=None):
    groups = data.get('rateLimitsByLimitId')
    group = groups.get('codex') if isinstance(groups, dict) else None
    if group is None:
        group = data.get('rateLimits')
    if not isinstance(group, dict) or group.get('limitId') not in (None, '', 'codex'):
        if not isinstance(groups, dict) and 'rateLimits' not in data:
            raise CheckError('invalid')
        return report('codex', {}, now)
    values = {}
    for slot in ('primary', 'secondary'):
        row = group.get(slot)
        if not isinstance(row, dict):
            continue
        minutes = row.get('windowDurationMins')
        if type(minutes) is not int or minutes not in (300, 10080):
            continue
        used = row.get('usedPercent')
        if type(used) in (int, float) and 0 <= used <= 100:
            key = '5h' if minutes == 300 else 'weekly'
            values.setdefault(key, (100 - used, timestamp(row.get('resetsAt'))))
    return report('codex', values, now)


def parse_claude(text, now=None):
    return report('claude', claude_auth.windows(text, now), now)


def parse_antigravity(data, now=None):
    command = data.get('command')
    body = command.get('data') if isinstance(command, dict) else None
    groups = body.get('groups') if isinstance(body, dict) else None
    if not isinstance(groups, list):
        raise CheckError('invalid')
    values = {}
    for group in groups:
        rows = group.get('buckets') if isinstance(group, dict) else None
        if not isinstance(rows, list):
            continue
        for row in rows:
            if not isinstance(row, dict) or row.get('id') not in ('gemini-5h', 'gemini-weekly'):
                continue
            n = row.get('remaining_fraction')
            if type(n) in (int, float) and 0 <= n <= 1:
                values.setdefault(row['id'][7:], (100 * n, timestamp(row.get('reset_time'))))
    return report('gemini', values, now)


def rpc(child, method, number=None, params=None):
    message = {'method': method}
    if params is not None:
        message['params'] = params
    if number is not None:
        message['id'] = number
    child.stdin.write(json.dumps(message).encode() + b'\n')
    child.stdin.flush()
    if number is None:
        return
    while True:
        raw = child.stdout.readline(MAX_OUTPUT + 1)
        if not raw:
            raise CheckError('temporary')
        if len(raw) > MAX_OUTPUT:
            raise CheckError('invalid')
        reply = document(raw)
        if 'method' in reply:
            if reply['method'] == 'account/updated' and method == 'account/rateLimits/read':
                raise CheckError('changed')
            if 'id' in reply:  # Never grant an approval or supply credentials.
                raise CheckError('unsupported')
            continue
        if type(reply.get('id')) is not int or reply['id'] != number:
            raise CheckError('invalid')
        if 'error' in reply:
            err = reply['error']
            code = err.get('code') if isinstance(err, dict) else None
            if code in (401, 403):
                raise CheckError('login')
            if code == -32601:
                raise CheckError('unsupported')
            if code in (408, 429, 500, 502, 503, 504, -32001, -32603):
                raise CheckError('temporary')
            raise CheckError('invalid')
        if not isinstance(reply.get('result'), dict):
            raise CheckError('invalid')
        return reply['result']


def fetch_codex(client, observed):
    with client.process(['app-server', '--stdio'], 15, rpc=True) as child:
        rpc(child, 'initialize', 1, {'clientInfo': {'name': 'quota', 'version': '1'}})
        rpc(child, 'initialized', params={})
        info = rpc(child, 'account/read', 2, {'refreshToken': False})
        account = info.get('account')
        if not isinstance(account, dict) or account.get('type') != 'chatgpt':
            raise CheckError('login')
        key = identity(info.get('userId') or account.get('email'), account.get('workspaceName'),
                       account.get('accountId'), account.get('workspaceId'))
        observed(key)
        try:
            result = parse_codex(rpc(child, 'account/rateLimits/read', 3))
        except CheckError as exc:
            if exc.args[0] != 'temporary':
                raise
            result = Usage('codex', error='temporary')
        child.stdin.close()
        try:
            child.wait(timeout=.5)
        except subprocess.TimeoutExpired:
            pass
        result.identity = key
        return result


def google_version(client):
    # Older clients might parse an unknown subcommand as prompt text.
    code, raw = client.capture(['--version'])
    match = re.fullmatch(r'(\d{1,5})\.(\d{1,5})\.(\d{1,5})', raw.strip())
    if code or not match or tuple(map(int, match.groups())) < (1, 5, 22):
        raise CheckError('unsupported')


def google_status(client):
    code, text = client.capture(['login', '--status'])
    if code:
        raise CheckError('login' if code == 1 else 'unsupported')
    match = re.search(r'\bsigned in as\s+([^\s<>]+@[^\s<>]+)', text, re.I)
    return identity(match[1]) if match else None


def google_usage(client):
    code, raw = client.capture(['usage', '--json'], 14)
    if code:
        raise CheckError('invalid')
    return parse_antigravity(document(raw))


def checked_query(provider, status, query, observed):
    # Two independent CLI invocations may straddle a login or workspace change.
    before = status()
    observed(before)
    try:
        result = query()
    except CheckError as exc:
        if exc.args[0] not in ('temporary', 'invalid'):
            raise
        result = Usage(provider, error=exc.args[0])
    after = status()
    if before != after:
        raise CheckError('changed')
    result.identity = after
    return result


def fetch(provider, cancel=None, observed=lambda _: None):
    try:
        name = {'gemini': 'agy', 'codex': 'codex', 'claude': 'claude'}[provider]
        client = Client(name, cancel or threading.Event())
        if provider == 'codex':
            return fetch_codex(client, observed)
        if provider == 'claude':
            marker = claude_auth.version(client)
            return checked_query(provider, lambda: identity(*claude_auth.status(client)),
                                 lambda: parse_claude(claude_auth.query(client, marker)), observed)
        google_version(client)
        return checked_query(provider, lambda: google_status(client), lambda: google_usage(client), observed)
    except CheckError as exc:
        return Usage(provider, error=exc.args[0])
    except Exception:
        # No exception details or CLI output go to logs, persistent state or the UI.
        return Usage(provider, error='invalid')
