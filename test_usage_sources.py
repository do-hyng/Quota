import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import claude_auth
import cli_process
from cli_process import CheckError, Client
from test_claude_auth import ZERO
from usage_sources import fetch, parse_antigravity, parse_codex, percentage


class ParsingTests(unittest.TestCase):
    def test_weekly_primary_and_deduplication(self):
        week = {'windowDurationMins': 10080, 'usedPercent': 17, 'resetsAt': 2000}
        group = {'primary': week}
        for data in [{'rateLimits': group}, {'rateLimitsByLimitId': {'codex': group}},
                     {'rateLimits': group, 'rateLimitsByLimitId': {'codex': group, 'other': group}}]:
            w = parse_codex(data, 1000).windows
            self.assertEqual(list(w), ['weekly'])
            self.assertEqual((w['weekly'].remaining, w['weekly'].resets_at), (83, 2000))
            self.assertFalse(parse_codex(data, 2000).windows)
        self.assertFalse(parse_codex({'rateLimits': group | {'limitId': 'other'}}).windows)

    def test_percent_edges(self):
        self.assertEqual([percentage(n) for n in [0, .4, 1, 99, 99.7, 100]],
                         ['0%', '<1%', '1%', '99%', '>99%', '100%'])
        for n in (None, True, -1, 101, '0', float('nan')):
            data = {'rateLimits': {'primary': {'windowDurationMins': 300, 'usedPercent': n}}}
            self.assertFalse(parse_codex(data).windows)

    def test_only_gemini_and_valid_reported_windows(self):
        rows = [{'id': 'gemini-5h', 'remaining_fraction': .004, 'reset_time': '2030-01-02T01:00:00Z'},
                {'id': 'gemini-weekly', 'remaining_fraction': .997, 'reset_time': 'unknown'}]
        unrelated = [{'id': k, 'remaining_fraction': 1} for k in ('claude-5h', 'gpt-weekly', 'gemini-daily')]
        data = {'command': {'data': {'groups': [{'buckets': unrelated}, {'buckets': rows}]}}}
        w = parse_antigravity(data, 1).windows
        self.assertEqual(percentage(w['5h'].remaining), '<1%')
        self.assertEqual(percentage(w['weekly'].remaining), '>99%')
        self.assertIsNone(w['weekly'].resets_at)
        self.assertNotIn('5h', parse_antigravity(data, w['5h'].resets_at).windows)
        for value in [False, 2, '0', None]:
            rows[:] = [{'id': 'gemini-5h', 'remaining_fraction': value}]
            self.assertFalse(parse_antigravity(data).windows)


class FakeCli(unittest.TestCase):
    """Spawn a real isolated child with synthetic stdout and exact argv assertions."""
    def setUp(self):
        self.temp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(claude_auth, 'BASE', self.temp))
        self.work = self.temp / 'scratch'
        self.enterContext(patch.object(cli_process, 'LOCAL', self.work))
        self.exe = self.enterContext(patch.object(cli_process, 'executable'))
        self.script = self.temp / 'fake.py'
        self.exe.return_value = [sys.executable, '-I', str(self.script)]

    def tearDown(self):
        self.assertFalse(list(self.work.rglob('quota-*')))

    def fake(self, body):
        self.script.write_text("""import json, sys, os, time
from pathlib import Path
args = sys.argv[1:]
assert not os.listdir()
print('PRIVATE STDERR', file=sys.stderr)
""" + body, encoding='utf8')

    def test_codex_sequence_and_no_turn(self):
        self.fake("""assert args == ['app-server', '--stdio']
for idx, method in enumerate(['initialize','initialized','account/read','account/rateLimits/read']):
    msg = json.loads(sys.stdin.readline())
    assert msg['method'] == method
    if idx == 1:
        assert 'id' not in msg
        print(json.dumps({'method':'account/updated'}), flush=True)
        continue
    if idx == 2:
        assert msg['params'] == {'refreshToken':False}
    results = [{},None,{'account':{'type':'chatgpt','email':'PRIVATE'}},
        {'rateLimits':{'primary':{'usedPercent':0,'windowDurationMins':300},
                       'secondary':{'usedPercent':100,'windowDurationMins':10080}}}]
    if idx == 3:
        assert not msg.get('params')
    print(json.dumps({'id':msg['id'],'result':results[idx]}),flush=True)
assert sys.stdin.read() == ''
""")
        result = fetch('codex')
        self.assertEqual(result.error, '')
        self.assertEqual([w.remaining for w in result.windows.values()], [100, 0])
        self.assertNotIn('PRIVATE', repr(result))
        original = self.script.read_text()
        self.fake(original.replace("assert not msg.get('params')",
                                   "print(json.dumps({'method':'account/updated'}),flush=True)"))
        self.assertEqual(fetch('codex').error, 'changed')
        self.fake(original.replace("'type':'chatgpt'", "'type':'apiKey'"))
        self.assertEqual(fetch('codex').error, 'login')

    def test_claude_argv_empty_strings_and_no_transcript(self):
        self.fake("""if args == ['--version']:
    print('2.1.358 (Claude Code)')
elif args == ['auth', 'status', '--json']:
    print(json.dumps(dict(loggedIn=True, authMethod='claude.ai', apiProvider='firstParty',
                          subscriptionType='max',email='PRIVATE@example.invalid',orgId='PRIVATE')))
else:
    assert args == ['-p','/usage','--output-format','json','--no-session-persistence','--safe-mode',
                    '--strict-mcp-config','--setting-sources','','--no-chrome','--tools','',
                    '--permission-prompts','none','--max-turns','0']
    print(""" + repr(json.dumps(ZERO | {'result': ZERO['result'] + '\nExtra usage\nPRIVATE TITLE'})) + ")\n")
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = fetch('claude')
        self.assertEqual(result.error, '')
        self.assertEqual(result.windows['5h'].remaining, 79)
        self.assertNotIn('PRIVATE', repr(result) + output.getvalue())
        self.assertEqual([p for p in self.temp.rglob('*') if p.is_file()], [self.script])

    def test_claude_logout_during_check(self):
        self.fake('''if args == ['--version']:
    print('2.1.358 (Claude Code)')
elif args == ['auth', 'status', '--json']:
    if Path(__file__).with_suffix('.queried').exists():
        sys.exit(1)
    print(json.dumps(dict(loggedIn=True, authMethod='claude.ai', apiProvider='firstParty',
                          subscriptionType='pro',email='PRIVATE@example.invalid')))
else:
    Path(__file__).with_suffix('.queried').touch()
    print(''' + repr(json.dumps(ZERO)) + ")\n")
        result = fetch('claude')
        self.assertEqual(result.error, 'login')
        self.assertFalse(result.windows)

    def test_login_and_version_fail_closed(self):
        for code, expected in [('2.1.357', 'unsupported'), ('2.1.358', 'login')]:
            self.fake(f"""if args == ['--version']:
    print('{code} (Claude Code)')
elif args == ['auth', 'status', '--json']:
    print('{{"loggedIn":false}}')
else:
    Path(__file__).with_suffix('.unexpected').touch()
""")
            self.assertEqual(fetch('claude').error, expected)
            self.assertFalse(self.script.with_suffix('.unexpected').exists())

    def test_agy_hidden_status_before_and_after(self):
        self.fake("""assert os.environ['AGY_CLI_DISABLE_AUTO_UPDATE']=='true'
if args == ['--version']:
    print('1.5.22')
elif args == ['login','--status']:
    print('Signed in as PRIVATE@example.invalid')
else:
    assert args == ['usage','--json']
    print('{"command":{"data":{"groups":[{"buckets":[{"id":"gemini-weekly","remaining_fraction":0.7}]}]}}}')
""")
        self.assertEqual(fetch('gemini').windows['weekly'].remaining, 70)
        self.assertEqual(Client('agy', threading.Event()).flags, cli_process.subprocess.DETACHED_PROCESS)
        self.fake(self.script.read_text().replace("print('Signed in as PRIVATE@example.invalid')",
                  """f = Path(__file__).with_suffix('.seen')
    print('Signed in as ' + ('other' if f.exists() else 'first') + '@example.invalid')
    f.touch()"""))
        self.assertEqual(fetch('gemini').error, 'changed')

    def test_unsupported_agy_never_receives_usage(self):
        self.fake("""if args == ['--version']:
    print('1.5.21')
else:
    Path(__file__).with_suffix('.unexpected').touch()
""")
        self.assertEqual(fetch('gemini').error, 'unsupported')
        self.assertFalse(self.script.with_suffix('.unexpected').exists())

    def test_malformed_missing_and_cancelled(self):
        for raw in ['{"value":NaN}', '{PRIVATE', 'null', '[]', '{"x":0,"x":1}']:
            self.fake("print(" + repr(raw) + ")")
            self.assertEqual(fetch('codex').error, 'invalid')
        event = threading.Event()
        event.set()
        self.assertEqual(fetch('gemini', event).error, 'temporary')
        self.exe.side_effect = CheckError('missing')
        for key in ['codex', 'claude', 'gemini']:
            self.assertEqual(fetch(key).error, 'missing')

    def test_hung_child_terminated(self):
        self.fake('time.sleep(60)')
        start = time.monotonic()
        with self.assertRaisesRegex(CheckError, 'temporary'):
            Client('agy', threading.Event(), seconds=.35).capture(['usage', '--json'])
        self.assertLess(time.monotonic() - start, 3)
