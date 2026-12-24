"""Synthetic Claude Code reports. Never consult the machine's login."""
from copy import deepcopy
from datetime import datetime
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import json

import claude_auth as claude
from cli_process import CheckError
from usage_sources import parse_claude

ZERO = {'type': 'result', 'subtype': 'success', 'is_error': False, 'local_command': 'usage',
        'num_turns': 0, 'duration_api_ms': 0, 'total_cost_usd': 0, 'modelUsage': {},
        'usage': {'input_tokens': 0, 'output_tokens': 0, 'cache_read_input_tokens': 0,
                  'cache_creation_input_tokens': 0},
        'result': 'Current session 21% used · Resets in 3h 1m\nCurrent week (all models) 17% used'}


def epoch(iso):
    return datetime.fromisoformat(iso).timestamp()


class ClaudeChecks(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(claude, 'BASE', self.base))
        self.enterContext(patch.object(claude, '_blocked', set()))

    def test_version_gate(self):
        for ver in ['2.1.357', '2.1.358-beta', '3.0.0', 'unknown', '2.1.358 extra']:
            self.client.capture.return_value = 0, ver + ' (Claude Code)'
            with self.assertRaisesRegex(CheckError, 'unsupported'):
                claude.version(self.client)
        self.client.capture.return_value = 0, '2.1.358 (Claude Code)'
        self.assertFalse(claude.version(self.client).exists())

    def test_subscription_only(self):
        good = {'loggedIn': True, 'authMethod': 'claude.ai', 'apiProvider': 'firstParty',
                'subscriptionType': 'pro'}
        for changes in [{'loggedIn': False}, {'authMethod': 'api_key'}, {'authMethod': 'oauth_token'},
                        {'apiProvider': 'other'}, {'subscriptionType': None}]:
            self.client.capture.return_value = 0, json.dumps(good | changes)
            with self.assertRaisesRegex(CheckError, 'login'):
                claude.status(self.client)
        self.client.capture.assert_called_with(['auth', 'status', '--json'])

    def test_each_safety_field_must_be_present_and_exact(self):
        self.assertTrue(claude.local_only(ZERO))
        for key in ['type', 'num_turns', 'duration_api_ms', 'total_cost_usd', 'usage', 'modelUsage', 'local_command']:
            self.assertFalse(claude.local_only({k: v for k, v in ZERO.items() if k != key}))
        for key in ['num_turns', 'duration_api_ms', 'total_cost_usd']:
            for bad in [1, False, None, '0']:
                self.assertFalse(claude.local_only(ZERO | {key: bad}))
        for key in ZERO['usage']:
            for bad in [7, False, None, '0']:
                data = deepcopy(ZERO)
                data['usage'][key] = bad
                self.assertFalse(claude.local_only(data))
        data = deepcopy(ZERO)
        data['usage']['cache_creation'] = {'ephemeral_5m_input_tokens': 10}
        self.assertFalse(claude.local_only(data))
        for invalid in [None, [], {'model': {}}]:
            self.assertFalse(claude.local_only(ZERO | {'modelUsage': invalid}))

    def test_model_activity_blocks_version_even_on_failed_exit_and_restart(self):
        for code in (0, 1):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmp, patch.object(claude, 'BASE', Path(tmp)):
                self.client.capture.return_value = 0, '2.1.358 (Claude Code)'
                marker = claude.version(self.client)
                self.client.capture.return_value = code, json.dumps(ZERO | {'num_turns': 1, 'result': 'PRIVATE'})
                with self.assertRaisesRegex(CheckError, 'blocked'):
                    claude.query(self.client, marker)
                claude._blocked.clear()
                self.client.capture.return_value = 0, '2.1.358 (Claude Code)'
                with self.assertRaisesRegex(CheckError, 'blocked'):
                    claude.version(self.client)
                self.assertEqual(marker.read_bytes(), b'')

    def test_mixed_output_fails_closed(self):
        self.client.capture.return_value = 0, 'notice\n' + json.dumps(ZERO | {'duration_api_ms': 200})
        marker = self.base / 'marker'
        with self.assertRaisesRegex(CheckError, 'blocked'):
            claude.query(self.client, marker)
        self.assertTrue(marker.exists())

    def test_never_relabel_previous_cli_bars_as_current(self):
        with self.assertRaisesRegex(CheckError, 'temporary'):
            parse_claude('Current session 5% used (as of 12:01)')
        result = parse_claude("Current session 5% used\nWhat’s contributing\nTitle as of today")
        self.assertEqual(result.windows['5h'].remaining, 95)

    def test_only_explicit_success(self):
        for change in [{'subtype': 'error'}, {'is_error': True}, {'is_error': 0}, {'result': []}]:
            self.client.capture.return_value = 0, json.dumps(ZERO | change)
            with self.assertRaises(CheckError):
                claude.query(self.client, self.base / 'marker')

    def test_heading_scope_and_conversation_text(self):
        text = """Current week (Sonnet only) 98% used
Current session:
  35% used
  Resets in 1h 2m
Current week 91% used
Current week (all models): 32.5% used · Resets in 2d 3h
Extra usage
Current session 90% used
What's contributing
PRIVATE TITLE 90% used"""
        w = parse_claude(text, 1000)
        self.assertEqual((w.windows['5h'].remaining, w.windows['5h'].resets_at), (65, 4720))
        self.assertEqual((w.windows['weekly'].remaining, w.windows['weekly'].resets_at), (67.5, 184600))
        self.assertNotIn('PRIVATE', repr(w))
        for line in ('Current week 52% used', 'Current week (Opus) 50% used', 'Current session 200% used',
                     'What’s contributing\nCurrent session 4% used', 'Last 24h\nCurrent week (all models) 2% used'):
            self.assertFalse(parse_claude(line).windows)

    def test_time_boundaries(self):
        now = epoch('2026-12-31T23:55:00+09:00')
        for label in ('Jan 1, 12am (Asia/Seoul)', '12:00am (Asia/Seoul)', '00:00 (Asia/Seoul)',
                      'Jan 1, 2027 at 00:00 (Asia/Seoul)', 'tomorrow at 12am (Asia/Seoul)', 'in 5 minutes'):
            self.assertEqual(claude.reset_time(label, now, '5h'), now + 300, label)
        self.assertEqual(claude.reset_time('Jan 1, 12pm (Asia/Seoul)', now, 'weekly'), now + 43500)
        old = parse_claude('Current week (all models) 60% used · Resets Dec 31, 10pm (Asia/Seoul)', now)
        self.assertFalse(old.windows)

    def test_ambiguous_reset_keeps_balance(self):
        for label in ('3pm (Mars/Olympus)', '3pm (CST)', '99:99 (UTC)', 'in 99d', '12', 'Feb 30, 4pm (UTC)'):
            row = parse_claude('Current session 100% used · resets ' + label, 0).windows['5h']
            self.assertEqual((row.remaining, row.resets_at), (0, None))
        for date in ('2026-03-08T05:00:00Z', '2026-11-01T04:00:00Z'):
            at = 'Mar 8, 2:30am' if '-03-' in date else 'Nov 1, 1:30am'
            self.assertIsNone(claude.reset_time(at + ' (America/New_York)', epoch(date), '5h'))
