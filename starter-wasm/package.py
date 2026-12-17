# SPDX-License-Identifier: MIT
"""Create the starter's installable plugin manifest from a locally built core Wasm module."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.module.open("rb") as module:
        data = module.read(64 * 1024 + 1)
    if len(data) > 64 * 1024 or not data.startswith(b"\x00asm\x01\x00\x00\x00"):
        parser.error("expected binary WebAssembly version 1 no larger than 64 KiB")
    manifest = {
        "format": "notepadcp-plugin",
        "id": "template-wasm-starter",
        "name": "Template Wasm Starter",
        "version": "1.0.0",
        "permissions": ["commands"],
        "wasm_hex": data.hex(),
        "commands": [
            {
                "id": "template-wasm-starter.uppercase-ascii",
                "name": "Uppercase ASCII",
                "action": {"op": "wasm", "export": "sample_upper"},
            }
        ],
    }
    with args.output.open("x", encoding="utf-8", newline="\n") as dest:
        json.dump(manifest, dest, indent=2)
        dest.write("\n")


if __name__ == "__main__":
    main()
