"""Claude Code status and the verified local /usage command only."""
import re
import time

from PySide6.QtCore import QDate, QDateTime, QTime, QTimeZone

from cli_process import BASE, CheckError, document

MINIMUM = (2, 1, 358)
# The public flags alone don't guarantee that print mode handles /usage locally.
# Add releases only after verifying local handling and the zero-usage contract.
VERIFIED = {(2, 1, 358)}
ARGS = ['-p', '/usage', '--output-format', 'json', '--no-session-persistence',
        '--safe-mode', '--strict-mcp-config', '--setting-sources', '', '--no-chrome',
        '--tools', '', '--permission-prompts', 'none', '--max-turns', '0']
_blocked = set()


def version(client):
    code, text = client.capture(['--version'])
    match = re.fullmatch(r'(\d{1,5})\.(\d{1,5})\.(\d{1,5}) \(Claude Code\)', text.strip())
    if code or not match:
        raise CheckError('unsupported')
    number = tuple(map(int, match.groups()))
    if number < MINIMUM or number not in VERIFIED:
        raise CheckError('unsupported')
    marker = BASE / ('blocked-claude-' + '.'.join(map(str, number)))
    if marker in _blocked or marker.exists():
        raise CheckError('blocked')
    return marker


def status(client):
    code, raw = client.capture(['auth', 'status', '--json'])
    if code == 1:
        raise CheckError('login')
    if code:
        raise CheckError('temporary')
    data = document(raw)
    if (data.get('loggedIn') is not True or data.get('authMethod') != 'claude.ai'
            or data.get('apiProvider') != 'firstParty'
            or data.get('subscriptionType') not in ('pro', 'max', 'ultra', 'team', 'enterprise')):
        raise CheckError('login')
    return data.get('email'), data.get('orgId')


def local_only(data):
    usage = data.get('usage')
    if not isinstance(usage, dict):
        return False
    counters = ('input_tokens', 'output_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens')
    if not all(type(usage.get(k)) is int and usage[k] == 0 for k in counters):
        return False

    def zero_tokens(obj):
        if isinstance(obj, dict):
            return all((type(v) is int and v == 0 if k.endswith('_tokens') else zero_tokens(v))
                       for k, v in obj.items())
        return not isinstance(obj, list) or all(map(zero_tokens, obj))

    return (data.get('type') == 'result' and data.get('local_command') == 'usage'
            and data.get('modelUsage') == {} and zero_tokens(usage)
            and all(type(data.get(k)) in (int, float) and data[k] == 0
                    for k in ('num_turns', 'duration_api_ms', 'total_cost_usd')))


def query(client, marker):
    code, raw = client.capture(ARGS, 13)
    if code and not raw.strip():
        raise CheckError('temporary')
    try:
        data = document(raw)
        safe = local_only(data)
    except (CheckError, RecursionError):
        # A mixed or malformed result cannot rule out a model invocation.
        safe = False
    if not safe:
        _blocked.add(marker)
        try:
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.touch()
        except OSError:
            pass  # The in-memory block still applies.
        raise CheckError('blocked')
    if code or data.get('subtype') != 'success' or data.get('is_error') is not False:
        raise CheckError('temporary')
    text = data.get('result')
    if not isinstance(text, str):
        raise CheckError('invalid')
    return text


_MONTHS = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
_CLOCK = re.compile(
    r'(?:(?:(?P<month>[a-z]{3}) (?P<day>\d{1,2})(?:,? (?P<year>\d{4}))?|(?P<when>tomorrow|today)),? )?'
    r'(?:at )?(?P<h>\d{1,2})(?::(?P<m>\d{2}))?\s*(?P<ampm>am|pm)?'
    r'(?: \((?P<zone>[A-Za-z0-9_+./-]{1,80})\))?', re.I)
_RELATIVE = re.compile(r'in\s+(?:(\d{1,2})\s*d(?:ays?)?\s*)?(?:(\d{1,3})\s*h(?:ours?)?\s*)?'
                       r'(?:(\d{1,3})\s*m(?:in(?:ute)?s?)?)?', re.I)


def reset_time(text, now, window):
    limit = 18000 if window == '5h' else 604800
    relative = _RELATIVE.fullmatch(text)
    if relative:
        d, h, m = (int(x or 0) for x in relative.groups())
        offset = ((24 * d + h) * 60 + m) * 60
        return now + offset if 0 < offset <= limit else None
    match = _CLOCK.fullmatch(text)
    if not match or not (match['m'] or match['ampm']):
        return None
    zone = match['zone']
    if zone and '/' not in zone and zone not in ('UTC', 'GMT'):
        return None
    tz = QTimeZone(zone.encode('ascii')) if zone else QTimeZone.systemTimeZone()
    hour = int(match['h'])
    if match['ampm']:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + 12 * (match['ampm'].lower() == 'pm')
    clock = QTime(hour, int(match['m'] or 0))
    if not tz.isValid() or not clock.isValid():
        return None
    today = QDateTime.fromSecsSinceEpoch(int(now), tz).date()
    if match['month']:
        month = match['month'].lower()
        if month not in _MONTHS:
            return None
        years = [int(match['year'])] if match['year'] else range(today.year() - 1, today.year() + 2)
        dates = [QDate(y, _MONTHS.index(month) + 1, int(match['day'])) for y in years]
    elif match['when']:
        dates = [today.addDays(int(match['when'].lower() == 'tomorrow'))]
    else:
        dates = [today, today.addDays(1)]
    for date in dates:
        wall = QDateTime(date, clock, tz, QDateTime.TransitionResolution.Reject)
        if wall.isValid():
            epoch = wall.toSecsSinceEpoch()
            if match['month'] or match['when']:
                if match['year'] and epoch <= now:
                    return epoch
                if -604800 <= epoch - now <= limit + 60:
                    return epoch
            elif 0 <= epoch - now <= min(86400, limit + 60):
                return epoch
    return None


def windows(text, now=None):
    now = time.time() if now is None else now
    lines = [' '.join(s.split()) for s in text.splitlines() if s.strip()]
    found = {}
    for i, line in enumerate(lines):
        if line.lower().startswith(("what's contributing", "what’s contributing", 'extra usage',
                                    'usage credits', 'last 24h', 'session cost', 'conversations')):
            break
        # /usage can return cached bars marked "as of" during rate limiting.
        if re.search(r'\bas of\b', line, re.I):
            raise CheckError('temporary')
        heading = re.match(r'^Current (session|week \(all models\))(?=:|\s|$):?\s*', line, re.I)
        if not heading:
            continue
        key = '5h' if heading[1].lower() == 'session' else 'weekly'
        value = line[heading.end():]
        if not value and i + 1 < len(lines):
            i += 1
            value = lines[i]
        used = re.match(r'^(\d{1,3}(?:\.\d+)?)%\s+used\b', value, re.I)
        if not used or float(used[1]) > 100:
            continue
        if i + 1 < len(lines) and lines[i + 1].lower().startswith('resets '):
            value += ' ' + lines[i + 1]
        reset = re.search(r'\bresets\s+(.+)$', value, re.I)
        when = reset_time(reset[1], now, key) if reset else None
        found.setdefault(key, (100 - float(used[1]), when))
    return found
