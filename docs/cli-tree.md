# CLI 树

下面只列出当前真实实现的命令，不把规划能力写成可调用接口。以下内容来自 `chatword --tree` 当前输出。

```text
chatword # Task-oriented Word and PDF workflows for ChatArch
├── --help # Show this message and exit
├── --version # Show the version and exit
├── --tree # Print the registered command tree
├── inspect [PATH] [--json] [-i] [-I] # Inspect a Word or PDF file before deeper processing
└── extract [PATH] [--output OUTPUT] [--force] [-i] [-I] # Extract plain text from a supported document
```

## 顶层入口

| 入口 | 状态 | 用途 |
| --- | --- | --- |
| `--help` | 已实现 | 查看命令和参数 |
| `--version` | 已实现 | 查看当前包版本 |
| `--tree` | 已实现 | 从当前 Click 注册表输出真实命令树 |

## 文档命令

<div class="grid cards" markdown>

-   **`inspect`**

    ---

    检查 `.docx`、`.pdf`、旧 `.doc` 或未知扩展。支持人类可读输出和 `--json`。

-   **`extract`**

    ---

    从 `.docx` 或 `.pdf` 抽取纯文本。支持 stdout、`-o` 文件输出和显式 `--force`。

</div>

## 输入契约

- `PATH` 缓存为可恢复的缺失参数：有 TTY 时可通过 `-i` 补问。
- `-I` 禁止交互，适合 Agent、CI 和 shell automation。
- `inspect --json` 是当前机器可读输出；`extract` 的机器接口是 stdout 或显式文件。

## 更新规则

新增或删除命令时，同时更新 CLI help/tree 测试、本页 runtime readback、能力地图和 README 命令摘要。
