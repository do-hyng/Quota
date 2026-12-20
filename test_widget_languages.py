"""Exercise local display strings without fetching usage data."""
import unittest

from usage_sources import WindowQuota
from widget_languages import LANGUAGES, language_code, reset_label


class WidgetLanguagesTests(unittest.TestCase):
    def test_language_codes_and_fallback(self):
        self.assertEqual(set(LANGUAGES), {
            'en', 'ko', 'ja', 'zh-CN', 'zh-TW', 'es', 'fr', 'de', 'pt-BR', 'ru',
        })
        for code in LANGUAGES:
            self.assertEqual(language_code(code), code)
        for value in (None, False, [], {}, 'und', 'ko-KR'):
            self.assertEqual(language_code(value), 'en')

    def test_existing_cache_notes(self):
        for language, strings in LANGUAGES.items():
            for note, expected in [('별도 표시 없음', strings.no_window), ('수치 제공 안 됨', strings.no_value),
                                   ('이용 제한 · CLI에서 확인', strings.restricted)]:
                self.assertEqual(reset_label(WindowQuota(note=note), 0, language), expected)

    def test_reset_boundaries(self):
        for code, strings in LANGUAGES.items():
            with self.subTest(code=code):
                def label(seconds):
                    return reset_label(WindowQuota(55, 100 + seconds, ''), 100, code)

                self.assertEqual(reset_label(WindowQuota(55, None, ''), 100, code), strings.no_reset)
                self.assertEqual(label(0), strings.checking)
                self.assertEqual(label(59), strings.under_minute)
                self.assertIn('1' + strings.minute, label(60))
                self.assertIn('2' + strings.hour, label(7200))
                self.assertIn('3' + strings.day, label(3 * 86400))
                self.assertNotIn('{}', label(3600))

    def test_korean_and_english_durations(self):
        for seconds, korean, english in [(93600, '1일 2시간 뒤 초기화', 'Resets in 1d 2h'),
                                         (3720, '1시간 2분 뒤 초기화', 'Resets in 1h 2m')]:
            quota = WindowQuota(50, seconds, '')
            self.assertEqual(reset_label(quota, 0, 'ko'), korean)
            self.assertEqual(reset_label(quota, 0), english)
