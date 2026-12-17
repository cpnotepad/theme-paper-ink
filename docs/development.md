# Paper & Ink development

This repository started from [NotepadCP's plugin template](https://github.com/notepadcp/plugin-template) at `c1fc6bf61f63cd6ffea020b6926159272ad374dd`. The manifest is independently usable with the current NotepadCP plugin format. It declares only `themes`; it does not run commands or request file or network access.

| Surface | Paper | Ink |
|---|---|---|
| Editor | `#F7F2E6` | `#191E29` |
| Editor text | `#29251F` | `#F0E9DA` |
| Selection | `#E0E5EF` | `#30394F` |
| Gutter | `#ECE4D5` | `#151922` |
| Accent | `#384F89` | `#E7BE80` |

The foreground, caret and all five syntax roles have a contrast ratio of at least 4.5:1 against both the editor background and selection. Gutter text also clears 4.5:1 against its own background. These are palette-level checks, not a claim about the accessibility of the host application.

- Check the manifest and palette: `python3 -m unittest discover -s tests -v`.
- Test the real host on an isolated copy: `bash scripts/check-host.sh /path/to/notepadcp ef7c5ee3d41613d4ad28d2a1a9acf60183385f9a`. This uses the host's CPUI offscreen tests, not native Windows UI. To save test screenshots, set `NCP_TEST_OUTPUT` to an absolute directory.
- Try the visual sample in [palette-sample.rs](../samples/palette-sample.rs). Select different text and check gutter legibility in both modes. The editor might render some roles differently, depending on the document language and highlighting rules.

Offscreen captures from NotepadCP 0.2.6: [Paper / Light](../samples/previews/paper-ink-light.png) · [Ink / Dark](../samples/previews/paper-ink-dark.png).

See [licensing](licensing.md) for scope.

## 中文

本项目从当前 NotepadCP 插件模板创建。浅深配色的正文、插入光标和五类语法颜色在编辑器背景及选中背景上的对比度均不低于 4.5:1，行号与行号栏背景也通过同一门槛。该结果只针对配色，不等于整套宿主的无障碍验收。

用 `python3 -m unittest discover -s tests -v` 校验。上述宿主脚本使用隔离配置与 CPUI 离屏运行，不会修改当前编辑器配置，也不代表 Windows 真机测试。可打开上面的 Rust 示例文件查看实际渲染。
