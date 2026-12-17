"""Offline consistency checks for original MIT source and retained SDK notice."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Licensing(unittest.TestCase):
    def test_original_and_sdk_are_mit(self):
        root = (ROOT / "LICENSE").read_text()
        sdk = (ROOT / "starter-wasm/LICENSE-SDK-MIT").read_text()
        for notice in (root, sdk):
            self.assertTrue(notice.startswith("MIT License"))
            self.assertIn("Copyright (c) 2026 NotepadCP contributors", notice)
            self.assertIn("substantial portions of the Software", notice)
            self.assertIn("THE SOFTWARE IS PROVIDED", notice)
        crate = (ROOT / "starter-wasm/Cargo.toml").read_text()
        self.assertRegex(crate, r'(?m)^license = "MIT"$')
        for file in ("scripts/import_udl.py", "starter-wasm/package.py",
                     "starter-wasm/src/lib.rs", "starter-wasm/src/sdk.rs"):
            self.assertRegex((ROOT / file).read_text(), r'(?m)^[#/]+ SPDX-License-Identifier: MIT$')

    def test_historical_grants_and_external_data(self):
        doc = (ROOT / "docs/licensing.md").read_text()
        for phrase in ("historical grant", "does not revoke", "No third-party code or data is relicensed",
                       "UDL\nconverter changes file format, not copyright"):
            self.assertIn(phrase, doc)
        for path in (ROOT / "README.md", ROOT / "README.zh-CN.md"):
            self.assertIn("(LICENSE)", path.read_text())

    def test_embedded_wasm_digest(self):
        folder = ROOT / "starter-wasm"
        import hashlib
        sums = dict(reversed(row.split()) for row in (folder / "examples/SHA256SUMS").read_text().splitlines())
        fixture = (folder / "examples/starter-wasm.json").read_bytes()
        self.assertEqual(hashlib.sha256(fixture).hexdigest(), sums["examples/starter-wasm.json"])
        self.assertEqual(hashlib.sha256(bytes.fromhex(json.loads(fixture)["wasm_hex"])).hexdigest(),
                         sums["notepadcp_wasm_starter.wasm"])


if __name__ == "__main__":
    unittest.main()
