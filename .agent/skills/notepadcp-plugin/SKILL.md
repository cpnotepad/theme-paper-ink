---
name: notepadcp-plugin
description: 在 NotepadCP 插件模板仓库创建、验证浅深主题、语法高亮、声明式和隔离 Wasm 选区命令；也用于移植 Notepad++ 命令和 UDL 语法数据。
---

# NotepadCP 插件开发

先读[组合示例](../../../example-notepadcp-plugin.json)、[双配色示例](../../../example-paired-theme.json)和[开发与移植指南](../../../docs/development.md)。
如可读取目标宿主源码，以主仓的 `docs/plugins.md` 和 `crates/plugins/src` 为准。不要改宿主限制来迁就清单。

## 生成清单

- 插件交付为一个 UTF-8 JSON 普通文件（最大 256 KiB）。不要用压缩包、符号链接、外部文件、URL 或安装脚本。
- 必填 `format: "notepadcp-plugin"`、`id`、`name`、`version`、`permissions`。只有一种插件格式；旧预览清单不受支持。`version` 是插件自身版本，如 `"1.0.0"`。
- 新项目改掉样例的插件、主题、语言和命令 ID。ID 以项目为前缀，格式 `[a-z][a-z0-9._-]{0,63}`，同类贡献全局唯一。升级时保持原 ID。名称与版本非空、无控制字符，最多 100 字节。
- 至少声明一项贡献。权限不重复，与实际非空数组精确匹配。不添加表外权限或宿主未定义字段。

| 贡献 | 权限 | 每插件上限 |
|---|---|---:|
| `themes` | `themes` | 32 |
| `languages` | `syntax` | 64 |
| `commands` | `commands` | 32 |

示例：不需要 Wasm 的 `.leafcfg` 高亮和文本命令。

```json
{
  "format": "notepadcp-plugin",
  "id": "leaf.editor",
  "name": "Leaf tools",
  "version": "1.0.0",
  "permissions": ["syntax", "commands"],
  "languages": [{
    "id": "leaf.config", "extensions": ["leafcfg"],
    "keywords": ["setting", "enabled"], "line_comments": ["#"],
    "block_comments": [["/*", "*/"]], "quotes": ["\""]
  }],
  "commands": [{
    "id": "leaf.bold", "name": "Wrap in bold",
    "action": {"op": "wrap", "before": "**", "after": "**"}
  }]
}
```

- **主题：** `id`、`name`，同一主题下必填 `light` 和 `dark`，各有 12 个颜色字段：`background`、`foreground`、`selection`、`gutter_background`、`gutter_foreground`、`caret`、`keyword`、`comment`、`string`、`number`、`markup`、`accent`。用十进制 RGB 整数 0–16777215。两组背景必须分别为浅色和深色，检查选择区、行号、光标与语法色可读性。不要写旧式扁平颜色字段。
- **高亮：** 必填语言 `id` 和 1–64 个无点扩展名，匹配 `[a-z][a-z0-9_-]{0,63}`，同一清单内不重复。关键词最多 4096 个，每个 1–64 字节，仅字母、数字、下划线或美元符。三类分隔符各最多 8 项，标记非空、无空白且 ≤16 字节。可选 `case_insensitive`（只折叠 ASCII）、`markup`、`markdown`。无正则、嵌套语法或注入；文件上限 2 MiB、最多 100000 个区间。
- **声明命令：** 用户主动调用后处理当前选区。支持 `wrap`、`insert_snippet`、`uppercase`、`lowercase`、`title_case`、`number_lines`、`sort_lines`、`dedupe_lines`、`json_pretty`、`json_compact`。参数位于 `action`；具体选项看[组合示例](../../../example-notepadcp-plugin.json)和宿主约定。前后缀或片段 ≤16 KiB，输入 ≤256 KiB，输出 ≤1 MiB，行操作 ≤32768 行。

## 选区算法与审核

当声明命令不能满足需求时，参考 [Rust/Wasm starter](../../../starter-wasm/README.md)。在相同清单追加动作 `{"op":"wasm","export":"sample_upper"}`，并嵌入一个十六进制 `wasm_hex` 模块；只在至少有一个 Wasm 命令时写模块。可以同包声明主题、语法和固定动作；包含 Wasm 的整包未审核前均不启用。

- 目标 `wasm32-unknown-unknown`，不是 WASI。编译后导出 `memory`、`ncp_buffer() -> i32`、`ncp_capacity() -> i32` 和每个 `(input_len: i32) -> i32` 命令。写回原缓冲区，返回 UTF-8 字节数；负数拒绝，零是空替换。
- 禁止导入和 start，单次调用使用全新实例。模块 ≤64 KiB，线性内存 ≤2 MiB，表 ≤1024 项，每次调用 800 万 fuel。出现异常、越界、非法 UTF-8 或超额时不得写回文档。
- 宿主按整个清单原始字节的 BLAKE3 摘要审核。即使格式空白变化也要重新批准；复制文件不能授信。只能由用户主动调用，不做后台执行，不给 Wasm 其他文档、文件、网络、进程或系统权限。
- Notepad++ 的 `getFuncsArray` 对应 JSON 命令，`SCI_GETSELTEXT` 对应选区输入，`SCI_REPLACESEL` 对应宿主提交替换和撤销。不要移植 DLL、Win32/Scintilla 句柄、通知回调、停靠窗口或 Lexilla，不宣称原生 ABI 兼容。
- [UDL 导入](../../../docs/import-udl.md)仅把可识别的本地规则转换为同格式的 `syntax` 清单。先核对省略项与真实高亮，不伪造不支持的字段。

## 验收和交付

1. 执行 `python3 -m unittest discover -s tests -v`。语法或模板单测通过不代表宿主已经验收。
2. 新进程用 `NOTEPADCP_CONFIG_DIR` 指定空的绝对目录。通过「插件管理 → 安装 JSON 清单」审查名称、能力和摘要。不要改用户日常配置。
3. 用 `example.samplecfg` 或实际代表性文件验证浅深主题、关键字、注释与 Unicode。选区执行命令，一次撤销恢复原文；禁用后贡献应消失。重复安装同 ID 应拒绝，先卸载再替换。
4. Wasm 要验证未批准安装副本不会注册任何贡献、批准后才能主动运行、重新启动保存精确授权、改一个空白后旧授权失效。使用临时文件检查错误能力被拒绝，不把无效清单当插件交付。
5. 报告清单、插件版本、实际能力、使用方法和验收结果。独立项目从该模板创建，不嵌套复制旧项目。自有内容使用 MIT，保留 SDK 声明和历史 CC0 权利；外部主题或 UDL 不随导入改成 MIT。详见[许可说明](../../../docs/licensing.md)。
