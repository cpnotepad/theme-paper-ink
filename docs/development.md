# NotepadCP plugin development

## Choose a starter

- [Combined manifest](../example-notepadcp-plugin.json) and [sample text](../example.samplecfg): install, select **Sample**, open the sample, and try **Wrap in bold**.
- [Theme only](../example-paired-theme.json): select both palettes of the same theme and test switching between them.
- [Portable selection command](../starter-wasm/src/lib.rs) and [installable example](../starter-wasm/examples/starter-wasm.json): uppercase ASCII letters without changing non-ASCII text.

Use one UTF-8 JSON manifest with `format: "notepadcp-plugin"`. Keep IDs stable
and use only permissions corresponding to contributions. A plugin can combine
palettes, lexical rules, declarative actions and Wasm commands. The
[authoring skill](../.agent/skills/notepadcp-plugin/SKILL.md) documents the exact
fields, limits and checks. Compatibility with older preview manifests is not
maintained before the first stable release. Rebuild using this template; the
host does not rewrite or delete older manifests.

For isolated testing, set `NOTEPADCP_CONFIG_DIR` to an empty absolute path and
launch a new editor process. Use **Plugins Admin → Install JSON manifest**
and inspect the capabilities. To replace a plugin, uninstall the old manifest
first. Keep original source and working documents outside the test profile.

## Build the exact portable sample

From the repository root, with Rustup and Python 3 available:

```sh
cd starter-wasm
cargo build --locked --release --target wasm32-unknown-unknown
python3 package.py target/wasm32-unknown-unknown/release/notepadcp_wasm_starter.wasm starter-local.json
```

The toolchain file pins Rust 1.100.1, and the checked-in Cargo configuration pins
the 64 KiB guest stack. The sample has no crate dependencies. No network is needed
after installing the compiler and target. The packager refuses to overwrite a
file. Compare the resulting module and manifest with
[SHA256SUMS](../starter-wasm/examples/SHA256SUMS). A different compiler or linker
configuration may produce different bytes and requires its own review. Do not
use a WASI target.

Install the included JSON or the file you built. Approve the exact fingerprint.
Select `hello 世界` and run **Uppercase ASCII**; expect `HELLO 世界`. Undo once,
disable and confirm the command disappears; re-enable, restart and check that
the approved artifact still runs.

Copy a test manifest that includes Wasm into an isolated profile without
installing it from the UI. Before exact approval, none of its contributions
should activate. Change only the whitespace of an authorized copy with the
editor closed; after restart it must require review again. The editor uses
BLAKE3 for exact-byte approval, distinct from the downloadable SHA-256 sums.

## Port a Notepad++ plugin

1. Extract the pure transformation; do not carry over DLL glue, Win32 handles
   or SDK headers. Only port code you have permission to redistribute.
2. Replace `getFuncsArray` with JSON command IDs, display names and exports.
   Replace `SCI_GETSELTEXT` and `SCI_REPLACESEL` with a supplied UTF-8 buffer
   and the returned output length. The host handles Undo and shortcuts.
3. In the Rust starter, customize `src/lib.rs`. Keep the handler signature,
   replace the manifest and command IDs with your own and choose a text
   approach that respects UTF-8. Use a fixed declarative action when it suffices.
4. Express supported highlighters and themes as data in the same manifest, or
   separate projects if they are useful independently. Neither requires Wasm
   on its own. No DLL hooks, file notifications, extension settings API,
   docking panel, native lexer, I/O or unattended tasks are available.

See the [Notepad++ developer guide](https://npp-user-manual.org/docs/plugins/#how-to-develop-a-plugin)
and [message reference](https://npp-user-manual.org/docs/plugin-communication/)
for the source API. This starter contains no Notepad++ code. For syntax data,
see [Notepad++ UDL import](import-udl.md). See [Licensing](licensing.md) for
historical and third-party notices.

## Wasm contract

The guest has no imports or start function. Only after explicit invocation
does it receive the UTF-8 selection in fresh memory. The result is a validated
in-place length; a negative value declines. Invalid ranges, UTF-8 or results
that exceed resource limits leave the document unchanged. A module is only
included when one or more commands use `"op": "wasm"`. The host does not grant
file, network, process, clipboard or other document access, and invokes no
background callbacks. The [authoring skill](../.agent/skills/notepadcp-plugin/SKILL.md)
lists the exact exports and resource limits.
