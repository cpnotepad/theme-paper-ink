# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
KEYS = {
    "background", "foreground", "selection", "gutter_background",
    "gutter_foreground", "caret", "keyword", "comment", "string",
    "number", "markup", "accent",
}
INKS = {"foreground", "caret", "keyword", "comment", "string", "number", "markup", "accent"}


def luminance(rgb):
    channel = lambda shift: ((rgb >> shift) & 255) / 255
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return sum(linear(channel(shift)) * weight
               for shift, weight in ((16, 0.2126), (8, 0.7152), (0, 0.0722)))


def contrast(a, b):
    low, high = sorted(map(luminance, (a, b)))
    return (high + 0.05) / (low + 0.05)


class ThemeChecks(unittest.TestCase):
    def setUp(self):
        self.file = ROOT / "paper-ink.notepadcp.json"
        self.plugin = json.loads(self.file.read_text(encoding="utf-8"))

    def test_exact_data_only_current_manifest(self):
        self.assertLessEqual(self.file.stat().st_size, 256 * 1024)
        self.assertEqual(set(self.plugin), {"format", "id", "name", "version", "permissions", "themes"})
        self.assertEqual(self.plugin["format"], "notepadcp-plugin")
        self.assertEqual(self.plugin["id"], "notepadcp-paper-ink")
        self.assertEqual(self.plugin["permissions"], ["themes"])
        self.assertRegex(self.plugin["version"], r"^[0-9]+\.[0-9]+\.[0-9]+$")
        self.assertEqual(len(self.plugin["themes"]), 1)

    def test_paired_distinct_complete_palettes(self):
        theme, = self.plugin["themes"]
        self.assertEqual(set(theme), {"id", "name", "light", "dark"})
        self.assertEqual(theme["id"], "paper-ink")
        for mode in ("light", "dark"):
            palette = theme[mode]
            self.assertEqual(set(palette), KEYS)
            self.assertTrue(all(type(v) is int and 0 <= v <= 0xFFFFFF for v in palette.values()))
        self.assertGreater(luminance(theme["light"]["background"]), 0.7)
        self.assertLess(luminance(theme["dark"]["background"]), 0.07)

    def test_readable_source_selection_and_gutter(self):
        theme, = self.plugin["themes"]
        for mode in ("light", "dark"):
            palette = theme[mode]
            for bg in ("background", "selection"):
                for ink in INKS:
                    with self.subTest(mode=mode, background=bg, role=ink):
                        self.assertGreaterEqual(contrast(palette[bg], palette[ink]), 4.5)
            self.assertGreaterEqual(contrast(palette["gutter_background"], palette["gutter_foreground"]), 4.5)

    def test_license_and_bilingual_entrypoints(self):
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text())
        for name in ("README.md", "README.zh-CN.md"):
            s = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("paper-ink.notepadcp.json", s)
            self.assertIn("docs/development.md", s)
