import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import claude_auth as auth


class ClaudeRenewalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.config = Path(self.temp.name) / 'claude'
        self.config.mkdir()
        self.path = self.config / '.credentials.json'
        self.path_patch = patch.object(auth, 'CREDENTIALS', self.path)
        self.path_patch.start()
        self.original = {
            'claudeAiOauth': {'accessToken': 'test-old-access', 'refreshToken': 'test-old-refresh',
                              'expiresAt': int((time.time() - 60) * 1000),
                              'subscriptionType': 'max', 'scopes': ['user:profile']},
            'unrelated': {'preserve': True},
        }
        self.path.write_text(json.dumps(self.original), encoding='utf-8')

    def tearDown(self):
        self.path_patch.stop()
        self.temp.cleanup()

    def test_fresh_login_does_not_make_a_token_request(self):
        self.original['claudeAiOauth']['expiresAt'] = int((time.time() + 7200) * 1000)
        self.path.write_text(json.dumps(self.original), encoding='utf-8')
        before = self.path.read_bytes()
        with patch.object(auth, 'exchange_refresh_token') as exchange:
            self.assertEqual(auth.access_token(), 'test-old-access')
            exchange.assert_not_called()
        self.assertEqual(self.path.read_bytes(), before)

    def test_renewal_saves_rotated_tokens_and_preserves_other_credentials(self):
        response = {'access_token': 'test-new-access', 'refresh_token': 'test-new-refresh',
                    'expires_in': 28800, 'scope': 'user:profile user:read'}
        with patch.object(auth, 'exchange_refresh_token', return_value=response):
            self.assertEqual(auth.access_token(), 'test-new-access')
        saved = json.loads(self.path.read_text(encoding='utf-8'))
        self.assertEqual(saved['unrelated'], self.original['unrelated'])
        self.assertEqual(saved['claudeAiOauth']['subscriptionType'], 'max')
        self.assertEqual(saved['claudeAiOauth']['refreshToken'], 'test-new-refresh')
        self.assertGreater(saved['claudeAiOauth']['expiresAt'], (time.time() + 28000) * 1000)
        self.assertEqual(saved['claudeAiOauth']['scopes'], ['user:profile', 'user:read'])
        self.assertEqual(list(self.config.iterdir()), [self.path])
        self.assertFalse(self.config.with_name('claude.lock').exists())

    def test_rejected_renewal_does_not_erase_login(self):
        before = self.path.read_bytes()
        with patch.object(auth, 'exchange_refresh_token', side_effect=auth.ClaudeAuthError('Claude 재로그인 필요')):
            with self.assertRaises(auth.ClaudeAuthError):
                auth.access_token()
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(list(self.config.iterdir()), [self.path])

    def test_another_clients_refresh_lock_is_respected(self):
        lock = self.config / '.oauth_refresh.lock'
        lock.mkdir()
        with patch.object(auth, 'exchange_refresh_token') as exchange:
            with self.assertRaises(auth.ClaudeAuthError):
                auth.access_token()
            exchange.assert_not_called()
        self.assertTrue(lock.is_dir())

    def test_manual_login_during_exchange_is_not_overwritten(self):
        def exchange(_):
            other = json.loads(json.dumps(self.original))
            other['claudeAiOauth'].update(accessToken='test-manual-login', refreshToken='test-manual-refresh',
                                         expiresAt=int((time.time() + 7200) * 1000))
            self.path.write_text(json.dumps(other), encoding='utf-8')
            return {'access_token': 'test-racing-access', 'refresh_token': 'test-racing-refresh', 'expires_in': 28800}
        with patch.object(auth, 'exchange_refresh_token', side_effect=exchange):
            self.assertEqual(auth.access_token(), 'test-manual-login')
        self.assertEqual(auth.read_credentials()['claudeAiOauth']['refreshToken'], 'test-manual-refresh')


if __name__ == '__main__':
    unittest.main()
