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
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name in ('SETTINGS', 'CACHE', 'FOCUS', 'CLOSE'):
            self.enterContext(patch.object(module, name, base / name))
        self.clock = self.enterContext(patch.object(module.time, 'time', return_value=1800000000))
        self.thread = self.enterContext(patch.object(module.threading, 'Thread'))
        self.widget = module.Widget(start_timers=False)
        self.addCleanup(self.widget.close)
        self.w = self.widget

    def complete(self, key, error='', identity=b'one'):
        result = module.Usage(key, error=error, identity=identity)
        if not error:
            result.checked_at = self.clock.return_value
            result.windows = {'5h': module.WindowQuota(42, result.checked_at + 1800),
                              'weekly': module.WindowQuota(67)}
        self.w.events.put((key, self.w.pending[key], identity, result))
        self.w.tick()

    def test_parallel_minimum_interval_and_independent_backoff(self):
        self.w.refresh()
        self.assertEqual(self.thread.call_count, 3)
        self.w.refresh()
        self.assertEqual(self.thread.call_count, 3)
        self.complete('gemini', 'temporary')
        self.complete('codex')
        self.clock.return_value += 29
        self.w.refresh()
        self.assertEqual(self.thread.call_count, 3)
        self.clock.return_value += 1
        self.w.refresh()
        self.assertEqual(set(self.w.pending), {'claude', 'codex'})
        self.assertEqual(self.thread.call_count, 4)
        self.clock.return_value += 30
        self.w.tick()
        self.assertIn('gemini', self.w.pending)
        self.assertEqual(self.thread.call_count, 5)

    def test_auto_period_and_shutdown(self):
        self.w.refresh()
        for key in self.w.results:
            self.complete(key)
        self.clock.return_value += 299
        self.w.tick()
        self.assertFalse(self.w.pending)
        self.clock.return_value += 1
        self.w.tick()
        self.assertEqual(len(self.w.pending), 3)
        self.w.close()
        self.w.refresh()
        self.assertTrue(self.w.cancel.is_set())
        self.assertFalse(self.w.pending)

    def test_change_and_late_result(self):
        self.w.refresh()
        old_ticket = self.w.pending['claude']
        self.complete('claude')
        self.clock.return_value += 31
        self.w.refresh()
        new_ticket = self.w.pending['claude']
        self.w.events.put(('claude', new_ticket, b'two', None))
        self.w.tick()
        self.assertFalse(self.w.results['claude'].windows)
        self.w.events.put(('claude', old_ticket, b'one', module.Usage('claude', {'5h': module.WindowQuota(42)})))
        self.w.tick()
        self.assertFalse(self.w.results['claude'].windows)
        self.assertIs(self.w.pending['claude'], new_ticket)
        self.complete('claude', 'changed', b'two')
        self.assertFalse(self.w.results['claude'].windows)

    def test_new_status_rejects_late_snapshot_for_same_ticket(self):
        self.w.refresh()
        key = 'gemini'
        ticket = self.w.pending[key]
        self.w.events.put((key, ticket, b'new', None))
        self.complete(key, identity=b'old')
        self.assertEqual(self.w.results[key].error, 'changed')
        self.assertFalse(self.w.results[key].windows)

    def test_hover_updates_without_polling(self):
        self.w.refresh()
        self.complete('codex')
        self.w.results['codex'].windows['5h'] = module.WindowQuota(80, 1800000062)
        self.w.set_hover('quota:codex:5h')
        self.w.tooltip_timer.stop()
        with patch.object(self.w.tooltip_window, 'isVisible', return_value=True):
            for second, expected in ((2, 'Resets in 1m'), (3, 'Resets in under a minute'), (62, 'No separate limit')):
                self.clock.return_value = 1800000000 + second
                self.w.tick()
                self.assertEqual(self.w.tooltip_window.text().splitlines()[0], expected)
        self.assertEqual(self.thread.call_count, 3)

    def test_stale_requires_same_identity_and_known_future_reset(self):
        self.w.refresh()
        for key in self.w.results:
            self.complete(key)
        self.clock.return_value += 300
        self.w.refresh()
        self.complete('codex', 'temporary')
        self.complete('claude', 'temporary', None)
        self.complete('gemini', 'temporary', b'two')
        self.assertFalse(self.w.results['claude'].windows)
        self.assertFalse(self.w.results['gemini'].windows)
        self.assertEqual(list(self.w.results['codex'].windows), ['5h'])
        text = self.w.tooltip_text('codex', '5h')
        self.assertIn('! Last checked', text)
        self.assertIn(module.time.strftime('%Y-%m-%d %H:%M', module.time.localtime(1800000000)), text)
        self.clock.return_value += 300
        self.w.tick()
        self.assertFalse(self.w.results['codex'].windows)

    def test_logout_invalid_and_blocked_never_reuse(self):
        self.w.refresh()
        for key in self.w.results:
            self.complete(key)
        self.clock.return_value += 31
        self.w.refresh()
        for key, error in zip(self.w.results, ['login', 'invalid', 'blocked']):
            self.complete(key, error)
            self.assertFalse(self.w.results[key].windows)
        self.assertIn('codex login', self.w.tooltip_text('codex', '5h'))

    def test_expiry_invalidates_display(self):
        self.w.refresh()
        self.complete('codex')
        self.clock.return_value += 1800
        self.w.tick()
        self.assertNotIn('5h', self.w.results['codex'].windows)
        self.assertIn('weekly', self.w.results['codex'].windows)

    def test_no_cached_values_or_account_data_even_on_restart(self):
        self.w.refresh()
        self.complete('codex', identity=b'PRIVATE')
        self.complete('claude', 'temporary')
        contents = module.read_local(module.CACHE)
        self.assertTrue(all(set(item) == {'until', 'attempt'} for item in contents.values()))
        restored = module.Widget(start_timers=False)
        self.addCleanup(restored.close)
        self.assertFalse(restored.results['codex'].windows)
        self.assertEqual(restored.next_allowed['claude'], self.clock.return_value + 60)
        restored.refresh()
        self.assertFalse(restored.pending)

    def test_corrupt_and_legacy_state(self):
        for raw in ['{broken', '[]', '{"codex":{"attempt":NaN,"until":1e90,"windows":{"5h":{"remaining":10}}}}',
                    '{"claude":{"until":[],"attempt":"private"}}']:
            module.CACHE.write_text(raw, encoding='utf8')
            restored = module.Widget(start_timers=False)
            self.assertFalse(any(s.windows for s in restored.results.values()))
            self.assertTrue(all(v <= self.clock.return_value for v in restored.next_allowed.values()))
            restored.close()


if __name__ == '__main__':
    unittest.main()
