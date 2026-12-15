# Quick Start

## Choose an installation

<div class="grid cards" markdown>

-   **Word documents**

    ---

    ```bash
    pip install "ChatWord[word]"
    ```

    Enables `.docx` inspection and text extraction.

-   **PDF documents**

    ---

    ```bash
    pip install "ChatWord[pdf]"
    ```

    Enables PDF metadata inspection and text extraction.

-   **Common document stack**

    ---

    ```bash
    pip install "ChatWord[all]"
    ```

    Installs the Word, PDF, and OCR dependency foundations together.

</div>

## Save a Word document as plain text

Run this example in an empty directory to create a three-paragraph `notes.docx`. Skip the first block to use an existing file with that name.

```bash
python - <<'PYTHON'
from docx import Document
doc = Document()
doc.add_heading("Release notes", 0)
doc.add_paragraph("Add keyboard shortcuts.")
doc.add_paragraph("Fix dark mode contrast.")
doc.save("notes.docx")
PYTHON
```

![ChatWord previews release notes, writes notes.txt and displays the saved text](assets/examples/extract-text.gif)

```bash
chatword extract notes.docx
chatword extract notes.docx -o notes.txt
cat notes.txt
```

The output of `cat notes.txt` should match the preview. Choose another output name if `notes.txt` already exists.

## Inspect the command surface

```bash
chatword --version
chatword --tree
chatword --tree-brief
```

The full tree includes parameter signatures. The brief tree keeps the same commands and descriptions without signatures.

## Inspect a document

```bash
chatword inspect ./example.docx
chatword inspect ./example.pdf --json
```

Human-readable output is useful in a terminal. `--json` is intended for agents, scripts, and CI.

## Extract text

```bash
chatword extract ./example.docx
chatword extract ./example.pdf -o ./example.txt
```

Existing output files are protected by default:

```bash
chatword extract ./example.pdf -o ./example.txt --force
```

Even with `--force`, the output path cannot be the input document.

## Interactive behavior

Use `-i` to allow a missing-path prompt and `-I` to disable prompting in automation:

```bash
chatword inspect -i
chatword inspect -I
```

## Development verification

```bash
pip install -e ".[dev,docs,word,pdf]"
python -m pytest -q
python -m build
mkdocs build --strict
```
