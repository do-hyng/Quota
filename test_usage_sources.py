import json
import os
import unittest
from unittest.mock import patch

from usage_sources import UsageError, parse_antigravity, parse_claude, parse_codex
import usage_sources as source


class QuotaParsingTests(unittest.TestCase):
    def test_codex_weekly_primary_is_not_mislabeled_as_five_hours(self):
        result = parse_codex({'rate_limit': {'primary_window': {
            'used_percent': 17, 'limit_window_seconds': 604800, 'reset_at': 1800000000},
            'secondary_window': None}}, now=1790000000)
        self.assertIsNone(result.windows['5h'].remaining)
        self.assertEqual(result.windows['weekly'].remaining, 83)

    def test_codex_periods_and_relative_reset(self):
        result = parse_codex({'rate_limit': {
            'primary_window': {'used_percent': 100, 'limit_window_seconds': 18000, 'reset_after_seconds': 60},
            'secondary_window': {'used_percent': 0, 'limit_window_seconds': 604800}}}, now=1000)
        self.assertEqual(result.windows['5h'].remaining, 0)
        self.assertEqual(result.windows['5h'].resets_at, 1060)
        self.assertEqual(result.windows['weekly'].remaining, 100)

    def test_claude_utilization_is_percent_not_fraction(self):
        result = parse_claude({'five_hour': {'utilization': 36.0, 'resets_at': '2026-12-11T13:00:00Z'},
                               'seven_day': {'utilization': 32}}, now=1000)
        self.assertEqual(result.windows['5h'].remaining, 64)
        self.assertEqual(result.windows['weekly'].remaining, 68)
        self.assertIsNotNone(result.windows['5h'].resets_at)

    def test_gemini_fraction_is_remaining_and_other_pool_is_excluded(self):
        result = parse_antigravity({'command': {'data': {'groups': [
            {'buckets': [{'id': '3p-5h', 'remaining_fraction': .01}]},
            {'buckets': [{'id': 'gemini-5h', 'remaining_fraction': .93},
                         {'id': 'gemini-weekly', 'remaining_fraction': .56}]}]}}}, now=1000)
        self.assertAlmostEqual(result.windows['5h'].remaining, 93)
        self.assertAlmostEqual(result.windows['weekly'].remaining, 56)

    def test_missing_or_invalid_value_is_not_full_or_zero(self):
        result = parse_claude({'five_hour': {'utilization': None}, 'seven_day': None}, now=1000)
        self.assertIsNone(result.windows['5h'].remaining)
        self.assertIsNone(result.windows['weekly'].remaining)
        with self.assertRaises(UsageError):
            parse_antigravity({'command': {'data': {'groups': []}}})

    def test_claude_unauthorized_refreshes_once_without_model_requests(self):
        with patch.object(source, 'claude_access_token', side_effect=['test-old', 'test-new']) as token, \
                patch.object(source, 'credential_version', return_value=123), \
                patch.object(source, 'request_json', side_effect=[UsageError('expired', status=401),
                    {'five_hour': {'utilization': 33}, 'seven_day': {'utilization': 35}}]) as request:
            result = source.fetch_claude()
            self.assertEqual(result.windows['5h'].remaining, 67)
            self.assertEqual(token.call_args_list[0].kwargs, {'force': False})
            self.assertEqual(token.call_args_list[1].kwargs, {'force': True})
            self.assertEqual(request.call_count, 2)
            self.assertTrue(all(call.args[0].endswith('/api/oauth/usage') for call in request.call_args_list))

    def test_claude_rate_limit_does_not_force_token_rotation_or_retry(self):
        with patch.object(source, 'claude_access_token', return_value='test-access') as token, \
                patch.object(source, 'request_json', side_effect=UsageError('wait', retry_after=3600)) as request:
            result = source.fetch('claude')
            self.assertEqual(result.retry_after, 3600)
            self.assertEqual(token.call_count, 1)
            self.assertEqual(request.call_count, 1)


class GeminiRefreshTests(unittest.TestCase):
    def setUp(self):
        self.login = self.enterContext(patch('win32cred.CredRead'))
        self.login.return_value = self.record('test-access', 3600)
        self.enterContext(patch.object(source.time, 'time', return_value=1000))
        self.request = self.enterContext(patch.object(source, 'request_json'))
        self.run = self.enterContext(patch.object(source.subprocess, 'run'))
        self.enterContext(patch.object(source.Path, 'is_file', return_value=True))
        self.run.return_value.stdout = json.dumps({'command': {'data': {'groups': [{'buckets': [
            {'id': 'gemini-5h', 'remaining_fraction': .75, 'reset_time': 5000},
            {'id': 'gemini-weekly', 'remaining_fraction': .25, 'reset_time': 8000},
        ]}]}}})
        self.project = {'cloudaicompanionProject': 'sample-project'}
        self.summary = {'groups': [{'buckets': [
            {'bucketId': '3p-5h', 'remainingFraction': 1},
            {'bucketId': 'gemini-5h', 'remainingFraction': .6, 'resetTime': '1970-01-01T01:00:00Z'},
            {'bucketId': 'gemini-weekly', 'remainingFraction': 0, 'resetTime': 9000},
        ]}]}

    @staticmethod
    def record(access, expiry):
        return {'CredentialBlob': json.dumps({'token': {'access_token': access, 'expiry': expiry}}).encode()}

    def test_direct_quota_without_process(self):
        self.request.side_effect = [self.project, self.summary]
        result = source.fetch_antigravity()
        self.assertEqual(result.windows['5h'].remaining, 60)
        self.assertEqual(result.windows['5h'].resets_at, 3600)
        self.assertEqual(result.windows['weekly'].remaining, 0)
        self.assertEqual(result.windows['weekly'].resets_at, 9000)
        self.assertEqual(self.request.call_args.args[2], {'project': 'sample-project'})
        self.assertNotIn('test-access', json.dumps(result.to_dict()))
        self.run.assert_not_called()

    def test_renew_once_then_read_new_login_on_next_poll(self):
        self.enterContext(patch.object(source, 'gemini_credential_version', return_value=200))
        self.login.side_effect = [self.record('old', 1060), self.record('new', 4600)]
        self.request.side_effect = [self.project, self.summary]
        self.assertEqual(source.fetch_antigravity().windows['5h'].remaining, 75)
        self.request.assert_not_called()
        self.assertEqual(source.fetch_antigravity().windows['5h'].remaining, 60)
        self.assertEqual(self.request.call_args.args[1]['Authorization'], 'Bearer new')
        self.run.assert_called_once()
        self.assertEqual(self.run.call_args.args[0][1:], ['usage', '--json'])

    def test_unauthorized_uses_cli_once(self):
        self.request.side_effect = [self.project, UsageError('expired', status=401)]
        self.assertEqual(source.fetch_antigravity().windows['weekly'].remaining, 25)
        self.run.assert_called_once()

    def test_unified_login_without_project_gets_quota_from_hidden_cli(self):
        self.request.return_value = {'allowedTiers': []}
        self.assertEqual(source.fetch_antigravity().windows['weekly'].remaining, 25)
        self.assertEqual(self.login.call_args_list[0].args[0], 'gemini:antigravity-unified')
        self.run.assert_called_once()
        self.assertEqual(self.run.call_args.args[0][1:], ['usage', '--json'])
        self.request.assert_called_once()

    def test_legacy_login_still_works_if_unified_is_missing(self):
        import pywintypes
        self.login.side_effect = [pywintypes.error(1168, 'CredRead', 'missing'), self.record('old', 3600)]
        self.request.side_effect = [self.project, self.summary]
        self.assertEqual(source.fetch_antigravity().windows['5h'].remaining, 60)
        self.assertEqual(self.login.call_args.args[0], 'gemini:antigravity')
        self.run.assert_not_called()

    def test_no_login_does_not_launch_cli(self):
        import pywintypes
        self.login.side_effect = pywintypes.error(1168, 'CredRead', 'missing')
        self.assertEqual(source.gemini_credential_version(), 0)
        self.assertTrue(source.fetch('gemini').error)
        self.run.assert_not_called()
        self.request.assert_not_called()

    def test_unified_access_failure_never_uses_a_different_login(self):
        import pywintypes
        self.login.side_effect = pywintypes.error(5, 'CredRead', 'denied')
        self.assertTrue(source.fetch('gemini').error)
        self.login.assert_called_once()
        self.assertIsNone(source.gemini_credential_version())
        self.run.assert_not_called()
        self.request.assert_not_called()

    @unittest.skipUnless(os.name == 'nt', 'Windows background CLI')
    def test_renewal_disables_updater_only_in_hidden_child(self):
        flag = 'AGY_CLI_DISABLE_AUTO_UPDATE'
        self.login.return_value = self.record('old', 1060)
        with patch.dict(os.environ, {flag: 'false'}):
            self.assertEqual(source.fetch_antigravity().windows['5h'].remaining, 75)
            self.assertEqual(os.environ[flag], 'false')
        self.run.assert_called_once()
        launch = self.run.call_args.kwargs
        self.assertEqual(launch['env'][flag], 'true')
        self.assertEqual(launch['creationflags'], source.subprocess.DETACHED_PROCESS)
        self.assertTrue(launch['startupinfo'].dwFlags & source.subprocess.STARTF_USESHOWWINDOW)
        self.assertEqual(launch['startupinfo'].wShowWindow, source.subprocess.SW_HIDE)
        self.assertEqual(launch['stdin'], source.subprocess.DEVNULL)

    def test_quota_failure_does_not_start_cli(self):
        for error in (UsageError('wait', retry_after=3600), UsageError('offline'), UsageError('denied', status=403)):
            self.request.side_effect = error
            result = source.fetch('gemini')
            self.assertEqual(result.error, str(error))
            self.assertEqual(result.retry_after, error.retry_after)
        self.run.assert_not_called()

    def test_missing_login_does_not_launch_login_window(self):
        self.login.return_value = {'CredentialBlob': b'{}'}
        self.assertTrue(source.fetch('gemini').error)
        self.request.assert_not_called()
        self.run.assert_not_called()


if __name__ == '__main__':
    unittest.main()
