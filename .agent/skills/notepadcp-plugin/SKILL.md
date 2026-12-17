---
name: notepadcp-plugin
description: Update Paper & Ink's paired NotepadCP palettes and verify their manifest, contrast, and actual editor installation.
---

# Maintain Paper & Ink

Read [the manifest](../../../paper-ink.notepadcp.json) and [development guide](../../../docs/development.md). The plugin ID `notepadcp-paper-ink` and theme ID `paper-ink` are stable. Maintain one paired theme and declare only `themes`: no languages, command actions, Wasm, URLs or runtime assets. The palette uses decimal RGB integers from 0 to 16777215.

Preserve the warm paper and slate/amber identities. Verify the foreground, caret and every syntax role against both document and selection backgrounds, and line numbers against their gutter background. Run `python3 -m unittest discover -s tests -v` and the documented independent host smoke test; never change the user's actual profile. Do not claim native Windows validation from offscreen tests. Keep both language READMEs concise and retain MIT attribution.
