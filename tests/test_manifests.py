"""Check the three starters use exactly the current format and declared capabilities."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"[a-z][a-z0-9._-]{0,63}\Z")
COLORS = set("background foreground selection gutter_background gutter_foreground caret keyword comment string number markup accent".split())
REQUIRED = {"format", "id", "name", "version", "permissions"}
ROLES = {"themes": "themes", "languages": "syntax", "commands": "commands"}


class Manifests(unittest.TestCase):
    def test_examples_are_valid_for_the_same_schema(self):
        for name in ("example-notepadcp-plugin.json", "example-paired-theme.json",
                     "starter-wasm/examples/starter-wasm.json"):
            with self.subTest(name=name):
                m=json.loads((ROOT/name).read_bytes())
                self.assertEqual(m["format"], "notepadcp-plugin")
                self.assertTrue(REQUIRED <= m.keys() <= REQUIRED | ROLES.keys() | {"wasm_hex"})
                self.assertRegex(m["id"], ID)
                self.assertEqual(sorted(m["permissions"]), sorted(v for k,v in ROLES.items() if m.get(k)))
                for t in m.get("themes", []):
                    self.assertEqual(set(t), {"id", "name", "light", "dark"})
                    for variant in ("light", "dark"):
                        self.assertEqual(set(t[variant]), COLORS)
                        self.assertTrue(all(type(x) is int and 0 <= x <= 16777215 for x in t[variant].values()))
                        bg=t[variant]["background"]
                        luminance=(bg>>16)*2126+((bg>>8)&255)*7152+(bg&255)*722
                        self.assertEqual(luminance<1275000, variant=="dark")
                wasm = any(c["action"]["op"] == "wasm" for c in m.get("commands", []))
                self.assertEqual(wasm, "wasm_hex" in m)
                if wasm:
                    self.assertTrue(bytes.fromhex(m["wasm_hex"]).startswith(b"\x00asm\x01\x00\x00\x00"))

    def test_skill_example_is_current_and_valid_json(self):
        skill=(ROOT/".agent/skills/notepadcp-plugin/SKILL.md").read_text()
        example=json.loads(skill.split("```json\n",1)[1].split("\n```",1)[0])
        self.assertEqual(example["format"], "notepadcp-plugin")
        self.assertEqual(example["permissions"], ["syntax", "commands"])
