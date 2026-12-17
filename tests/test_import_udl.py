"""Local synthetic UDL and defensive-input acceptance tests."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/import_udl.py"
FIXTURE = ROOT / "tests/fixtures/udl-synthetic.xml"


class UdlImport(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "plugin.json"

    def run_import(self, source, *opts, output=None):
        return subprocess.run([sys.executable, str(CLI), str(source),
                               str(output or self.out), "--id", "fixture-udl", *opts],
                              capture_output=True, text=True)

    def test_partial_english_mapping_and_warnings(self):
        result = self.run_import(FIXTURE, "--language", "Fixture Config")
        self.assertEqual(result.returncode, 0, result.stderr)
        m = json.loads(self.out.read_bytes())
        self.assertEqual(m["format"], "notepadcp-plugin")
        self.assertNotIn("api_version", m)
        self.assertEqual(m["permissions"], ["syntax"])
        self.assertEqual(m["languages"][0], {
            "id":"fixture-udl", "extensions":["fixturecfg","fixtureconf"],
            "keywords":["$flag","disabled","enabled","setting"], "case_insensitive":True,
            "line_comments":["#","//"], "block_comments":[["/*","*/"]], "quotes":['"'],
        })
        for expected in ("prefix matching", "Delimiter group 2", "number rules", "Operator styles", "font styles"):
            self.assertIn(expected, result.stderr)

    def test_chinese_stable_bytes_and_no_clobber(self):
        args = ("--language", "中文配置", "--strict")
        self.assertEqual(self.run_import(FIXTURE,*args).returncode,0)
        data=self.out.read_bytes()
        self.assertIn("设置".encode(),data)
        self.assertEqual(json.loads(data)["languages"][0]["quotes"],["'"])
        self.assertNotEqual(self.run_import(FIXTURE,*args).returncode,0)
        self.assertEqual(self.out.read_bytes(),data)
        copy=self.root/"copy.json"
        self.assertEqual(self.run_import(FIXTURE,*args,output=copy).returncode,0)
        self.assertEqual(copy.read_bytes(),data)

    def test_multilanguage_selection_and_strict_rejection(self):
        self.assertNotEqual(self.run_import(FIXTURE).returncode,0)
        self.assertNotEqual(self.run_import(FIXTURE,"--language","Fixture Config","--strict").returncode,0)
        self.assertFalse(self.out.exists())

    def test_dtd_entity_encoding_and_size(self):
        for s in [
            b'<!DOCTYPE NotepadPlus SYSTEM "fixture.dtd"><NotepadPlus/>',
            b'<!DOCTYPE NotepadPlus [<!ENTITY demo "value">]><NotepadPlus>&demo;</NotepadPlus>',
            '<NotepadPlus/>'.encode("utf-16"),
            b' '*(512*1024+1),
        ]:
            src=self.root/"rejected.xml";src.write_bytes(s)
            self.assertNotEqual(self.run_import(src).returncode,0)
            self.assertFalse(self.out.exists())

    def test_unsupported_nesting_multiline_and_ambiguous_comments(self):
        text = FIXTURE.read_text().replace('nesting="0"', 'nesting="1"').replace('forcePureLC="0"', 'forcePureLC="2"').replace('03/* 04*/','03/* 03&lt;* 04*/ 04*&gt;')
        src=self.root/"unsupported.xml";src.write_text(text,encoding="utf-8")
        result=self.run_import(src,"--language","Fixture Config")
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn("nesting",result.stderr)
        self.assertIn("Position-limited",result.stderr)
        self.assertIn("Ambiguous",result.stderr)
        lang=json.loads(self.out.read_bytes())["languages"][0]
        for x in ("quotes","block_comments","line_comments"):
            self.assertNotIn(x,lang)


if __name__ == "__main__":
    unittest.main()
