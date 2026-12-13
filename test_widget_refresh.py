from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication
import qt_widget as module


class WidgetLaunchTests(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(module, 'BASE', base))
        self.enterContext(patch.object(module, 'CLOSE', base / 'close.request'))
        self.enterContext(patch.object(module, 'FOCUS', base / 'show.request'))

    def test_restart_while_closed_starts_without_sending_close(self):
        with module.single_instance(restart=True):
            self.assertFalse(module.CLOSE.exists())
            self.assertFalse(module.FOCUS.exists())

    def test_restart_waits_for_previous_widget_to_finish(self):
        old = self.enterContext(module.single_instance())

        def finish_shutdown(_):
            self.assertTrue(module.CLOSE.exists())
            old.close()

        with patch.object(module.time, 'sleep', side_effect=finish_shutdown) as wait:
            with module.single_instance(restart=True):
                wait.assert_called_once()
                self.assertIsNone(module.try_lock(module.BASE / 'widget.lock'))
                self.assertFalse(module.FOCUS.exists())

    def test_direct_launch_keeps_current_widget(self):
        with module.single_instance():
            self.assertIsNone(module.single_instance())
            self.assertTrue(module.FOCUS.exists())
            self.assertFalse(module.CLOSE.exists())

    def test_overlapping_launch_does_not_request_another_shutdown(self):
        with module.try_lock(module.BASE / 'startup.lock'), patch.object(module, 'single_instance') as acquire:
            module.main()
            acquire.assert_not_called()


class RefreshSchedulingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.patches = [patch.object(module, 'SETTINGS', base / 'settings.json'),
                        patch.object(module, 'CACHE', base / 'cache.json'),
                        patch.object(module, 'credential_version', return_value=100),
                        patch.object(module.time, 'time', return_value=1800000000),
                        patch.object(module.threading, 'Thread')]
        values = [item.start() for item in self.patches]
        self.version, self.clock, self.thread = values[2:]
        self.widget = module.Widget(start_timers=False)

    def tearDown(self):
        self.widget.close()
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def requested(self):
        return self.thread.call_args.kwargs['args'][1]

    def test_one_providers_cooldown_does_not_stop_other_providers(self):
        self.widget.next_allowed['claude'] = 1800003600
        self.widget.refresh()
        self.assertEqual(set(self.requested()), {'codex', 'gemini'})
        self.widget.refresh()
        self.assertEqual(self.thread.call_count, 1)

    def test_manual_refresh_still_respects_thirty_seconds(self):
        for key in self.widget.results:
            self.widget.last_attempt[key] = 1799999990
        self.widget.refresh()
        self.thread.assert_not_called()

    def test_relogin_retries_claude_without_clearing_other_cooldowns(self):
        for key in self.widget.results:
            self.widget.next_allowed[key] = 1800003600
            self.widget.next_refresh[key] = 1800003600
        self.version.return_value = 200
        self.widget.tick()
        self.assertEqual(self.requested(), ('claude',))
        self.assertEqual(self.widget.next_allowed['codex'], 1800003600)
        self.assertEqual(self.widget.next_allowed['gemini'], 1800003600)

    def test_rate_limit_wait_survives_restart(self):
        for key in self.widget.results:
            self.widget.next_refresh[key] = 1800000300
        self.widget.events.put(module.Usage('claude', error='잠시 후 다시 조회', retry_after=3600,
                                            credential_version=100))
        self.widget.tick()
        self.thread.assert_not_called()
        restored = module.Widget(start_timers=False)
        try:
            self.assertEqual(restored.next_allowed['claude'], 1800003600)
            restored.refresh()
            self.assertNotIn('claude', self.requested())
        finally:
            restored.close()

    def test_own_token_renewal_does_not_trigger_a_duplicate_request(self):
        for key in self.widget.results:
            self.widget.next_refresh[key] = 1800000300
        self.version.return_value = 200
        self.widget.events.put(module.Usage('claude', checked_at=1800000000, credential_version=200))
        self.widget.tick()
        self.thread.assert_not_called()
        self.assertEqual(self.widget.claude_auth_stamp, 200)

    def test_relogin_during_inflight_request_is_detected_after_result(self):
        for key in self.widget.results:
            self.widget.next_refresh[key] = 1800000300
        self.widget.pending.add('claude')
        self.version.return_value = 200
        self.widget.tick()
        self.thread.assert_not_called()
        self.widget.events.put(module.Usage('claude', error='잠시 후 다시 조회', retry_after=3600,
                                            credential_version=100))
        self.widget.tick()
        self.assertEqual(self.requested(), ('claude',))


if __name__ == '__main__':
    unittest.main()
