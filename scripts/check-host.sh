#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
if [[ $# != 2 ]]; then
  echo "usage: $0 NOTEPADCP_GIT_CHECKOUT COMMIT" >&2
  exit 2
fi
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
commit=$(git -C "$1" rev-parse --verify "$2^{commit}")
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
git -C "$1" archive "$commit" | tar -x -C "$scratch"
cat "$root/tests/host-install.rs" >> "$scratch/src/tests.rs"
export NCP_THEME_CHECK_MANIFEST="$root/paper-ink.notepadcp.json"
export NCP_THEME_CHECK_SAMPLE="$root/samples/palette-sample.rs"
echo "Checking Paper & Ink with NotepadCP $commit"
(cd "$scratch" && cargo test --locked --offline --bin NotepadCP paper_ink_install_switch_render_and_remove)
