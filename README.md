<div align="center">
    <a href="https://pypi.python.org/pypi/ChatWord">
        <img src="https://img.shields.io/pypi/v/ChatWord.svg" alt="PyPI version" />
    </a>
    <a href="https://github.com/ChatArch/ChatWord/actions/workflows/ci.yml">
        <img src="https://github.com/ChatArch/ChatWord/actions/workflows/ci.yml/badge.svg" alt="Tests" />
    </a>
    <a href="https://arch.gh.wzhecnu.cn/ChatWord/">
        <img src="https://img.shields.io/badge/docs-mkdocs-blue.svg" alt="Documentation" />
    </a>
</div>

<div align="center">

**简体中文** | [英文版](README.en.md)
</div>

# ChatWord

ChatWord 为 ChatArch 提供 Word/PDF 文档检查、纯文本抽取与自动化接口。

[完整文档](https://arch.gh.wzhecnu.cn/ChatWord/) · [快速开始](https://arch.gh.wzhecnu.cn/ChatWord/quickstart/) · [CLI 树](https://arch.gh.wzhecnu.cn/ChatWord/cli-tree/) · [能力地图](https://arch.gh.wzhecnu.cn/ChatWord/capability-map/)

## 快速开始

```bash
pip install -e ".[dev,word,pdf]"
chatword --tree
chatword --tree-brief
chatword inspect ./example.docx
chatword extract ./example.pdf -o ./example.txt
python -m pytest -q
python -m build
```

## 把 Word 文档保存为纯文本

安装 `ChatWord[word]` 后，在当前目录准备一份 `notes.docx`。先在终端预览文字，再用 `-o` 写入文件。

![ChatWord 提取示例发布说明，写入 notes.txt，再显示文件内容](docs/assets/examples/extract-text.gif)

```bash
python -m pip install "ChatWord[word]"
chatword extract notes.docx
chatword extract notes.docx -o notes.txt
cat notes.txt
```

`cat notes.txt` 显示的内容应与第一次预览相同。如果 `notes.txt` 已存在，请换一个输出文件名。

## Word/PDF 依赖

基础安装只包含 CLI 运行时；文档解析依赖按任务拆成 optional extras：

```bash
pip install "ChatWord[word]"   # python-docx, mammoth
pip install "ChatWord[pdf]"    # pypdf, pdfplumber
pip install "ChatWord[ocr]"    # pdf2image, pytesseract；还需要系统 OCR 工具
pip install "ChatWord[all]"    # 常见 Word/PDF/OCR 栈
```

## 任务导向 CLI

- `chatword inspect FILE [--json]`：识别文档类型、大小、解析器可用性和轻量元数据。
- `chatword extract FILE [-o OUTPUT] [--force]`：从 `.docx` 或 `.pdf` 抽取纯文本；默认拒绝覆盖已有输出，且始终拒绝覆盖输入文档。
- 完整命令面见 [CLI 树](https://arch.gh.wzhecnu.cn/ChatWord/cli-tree/)，设计与 Python API 映射见 [CLI 设计](https://arch.gh.wzhecnu.cn/ChatWord/cli-design/)。

## CLI 规范

这个包依赖 `chatstyle>=0.2.0,<0.3.0`。当前没有 env/profile/config 行为，因此不声明 ChatEnv provider 或运行时依赖。CLI 使用：

- `CommandSchema` / `CommandField` 描述输入。
- `add_interactive_option()` 提供统一 `-i/-I`。
- `resolve_command_inputs()` 统一缺参补问、默认值、TTY 与校验。
- `add_tree_option()` 从真实 Click 注册表提供 `--tree` 与 `--tree-brief`。

## 目录结构

- `src/`：包源码
- `tests/`：CLI、parser、错误契约和输出安全测试
- `docs/`：按 `.en.md` 镜像维护的中英文 MkDocs 文档

## 开发说明

扩展脚手架前，先阅读 `DEVELOP.md` 和 `AGENTS.md`。
