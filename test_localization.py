"""Keep published guide navigation, previews and countdowns in sync with the app."""
from pathlib import Path
import re
import tempfile
import unittest

import build
from usage_sources import WindowQuota, parse_antigravity, parse_claude, parse_codex
from widget_languages import LANGUAGES, reset_label


class GuideTests(unittest.TestCase):
    def test_every_language_links_to_all_other_guides_and_its_preview(self):
        root = build.ROOT
        pages = {key: root / ('README.md' if key == 'en' else f'docs/README.{key}.md')
                 for key in LANGUAGES}
        previews = set()
        for key, page in pages.items():
            with self.subTest(language=key):
                text = page.read_text(encoding='utf-8')
                self.assertIn(f'**{LANGUAGES[key].name}**', text)
                links = dict(re.findall(r'\[([^\]]+)\]\(([^)]+)\)', text))
                for other, guide in pages.items():
                    if key != other:
                        self.assertEqual((page.parent / links[LANGUAGES[other].name]).resolve(), guide)
                images = re.findall(r'!\[.*?\]\(([^)]+)\)', text)
                self.assertEqual(len(images), 1)
                image = (page.parent / images[0]).resolve()
                name = 'preview.png' if key == 'en' else f'preview-{key}.png'
                self.assertEqual(image, root / 'assets' / name)
                self.assertTrue(image.read_bytes().startswith(b'\x89PNG'))
                previews.add(image)
                self.assertIn('/releases/latest/download/Quota-Windows-x64.zip', text)
        self.assertEqual(len(previews), 10)

    def test_packaged_guides(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            build.write_guides(base)
            for code, lang in LANGUAGES.items():
                guide = base / ('USER_GUIDE.txt' if code == 'en' else f'guides/{code}.txt')
                text = guide.read_text(encoding='utf-8-sig')
                for command in ('codex login', 'claude auth login', 'agy login'):
                    self.assertIn(command, text)
                if code != 'en':
                    self.assertIn(lang.guide, text)
                self.assertNotIn('](', text)
                self.assertNotIn('**', text)


class ResetTimeTests(unittest.TestCase):
    def test_matching_deadlines_in_three_provider_formats(self):
        now = 1704067200  # 2024-01-01 00:00 UTC
        results = [
            parse_codex({'rate_limit': {'primary_window': {
                'limit_window_seconds': 18000, 'used_percent': 20, 'reset_after_seconds': 3720}}}, now),
            parse_claude({'five_hour': {'utilization': 20, 'resets_at': '2024-01-01T10:02:00+09:00'}}, now),
            parse_antigravity({'groups': [{'buckets': [{'bucketId': 'gemini-5h', 'remainingFraction': .8,
                                                       'resetTime': '2024-01-01T01:02:00Z'}]}]}, now),
        ]
        for result in results:
            quota = result.windows['5h']
            self.assertEqual(quota.resets_at, now + 3720)
            self.assertEqual(quota.remaining, 80)
            for code, lang in LANGUAGES.items():
                self.assertEqual(reset_label(quota, now, code),
                                 lang.reset.format(f'1{lang.hour}{lang.separator}2{lang.minute}'))
                self.assertEqual(reset_label(quota, now + 3661, code), lang.under_minute)
                self.assertEqual(reset_label(quota, now + 3720, code), lang.checking)

    def test_day_and_hour_boundaries(self):
        def label(code, seconds):
            return reset_label(WindowQuota(50, seconds, ''), 0, code)
        self.assertEqual(label('ja', 86400), 'あと1日でリセット')
        self.assertEqual(label('ko', 3600), '1시간 뒤 초기화')
        self.assertEqual(label('de', 86400), 'Nächster Reset in 1 Tag')
        self.assertEqual(label('de', 172800), 'Nächster Reset in 2 Tagen')
        for code, lang in LANGUAGES.items():
            self.assertEqual(label(code, 0), lang.checking)
            self.assertEqual(label(code, 3599), lang.reset.format('59' + lang.minute))
            self.assertEqual(label(code, 3600), lang.reset.format('1' + lang.hour))
            self.assertEqual(label(code, 86399), lang.reset.format(f'23{lang.hour}{lang.separator}59{lang.minute}'))
