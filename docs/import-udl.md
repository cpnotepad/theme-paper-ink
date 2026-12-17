# Import a Notepad++ UDL as syntax data

The converter preserves a conservative subset of the
[Notepad++ User Defined Language system](https://npp-user-manual.org/docs/user-defined-language-system/).
It needs Python 3 and the standard library only. It reads a local UTF-8
Notepad++ UDL 2.0/2.1 XML export and writes a single NotepadCP plugin manifest
with the `syntax` capability. It does not load DLLs, run XML content, reach the network,
or install the output. Only convert definitions you have permission to use.

```sh
python3 scripts/import_udl.py original.xml converted.json --id my-project.config
```

If the XML contains more than one definition, pass its exact displayed name
with `--language`. Repeat `--extension` to add simple extensions explicitly.
The converter never overwrites a file. It prints any omitted rules to stderr;
`--strict` refuses to write if any omissions are detected. The same source and
arguments produce the same JSON bytes. Input is limited to 512 KiB, UTF-8
with or without BOM. DTDs, custom entities and non-UDL XML are rejected.

| Supported in the converted data | Limitations and omissions |
| --- | --- |
| Simple extensions, lowercase and without leading dot | Patterns and compound suffixes are not mapped. If the extension overlaps other syntax plugins, check detection or select the language manually. |
| Exact keyword groups and Unicode words | Groups share one host keyword style. Prefix matches, phrases, punctuation-bearing tokens and digit-prefixed terms are omitted. The host only folds ASCII; cased non-ASCII words in case-insensitive definitions are omitted. |
| Line comments without location restrictions or continuations | The host scans to LF (including CRLF); early endings, continued lines and position restrictions are omitted. Do not assume equivalent results on CR-only files. |
| One unambiguous block-comment start/end pair | Multiple alternatives, nesting and grouped fields are omitted. |
| Symmetric single and double quotes with an explicit backslash escape | Other delimiters, quote pairs, unspecified/custom escapes, multiline string rules and embedded lexical states are omitted. |
| Generic host number styling and current theme palette | Custom decimal separators, number sub-rules, token-group colors/fonts, operator styles and UDL folding are not imported. Host numeric highlighting is not configured by this converter. |

If the definition advertises nesting, the converter omits all comment/quote
rules rather than guessing their effect. NotepadCP and Notepad++ tokenize
differently; inspect an actual representative file before distributing a
converted plugin. The conversion uses the
[Notepad++ UDL examples](https://github.com/notepad-plus-plus/userDefinedLanguages)
to interpret serialized comment and delimiter slots. No upstream plugin code
or bundled UDL was copied.

## Test

Run `python3 -m unittest discover -s tests -v`. Tests use a synthetic bilingual
fixture. To inspect the Chinese definition separately:

```sh
python3 scripts/import_udl.py tests/fixtures/udl-synthetic.xml demo.json \
   --id my-project.demo-zh --language 中文配置 --strict
```

Use an isolated NotepadCP profile, install the JSON through Plugins Admin, and
open a `.fixturezh` file containing `设置 # 中文`, then a new line with
`'字符'`. Confirm separate keyword, comment and string highlighting. The
converter does not enable Wasm or produce a command plugin.
