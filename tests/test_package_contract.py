from pathlib import Path

from chatstyle import render_click_tree

from chatword.cli import main


ROOT = Path(__file__).resolve().parents[1]


def _text_blocks(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    return [chunk.split("```", 1)[0].rstrip() for chunk in text.split("```text\n")[1:]]


def test_runtime_and_docs_dependency_contract() -> None:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    cli = (ROOT / "src" / "chatword" / "cli.py").read_text(encoding="utf-8")

    assert '"click>=8.1,<9.0"' in pyproject
    assert '"chatstyle>=0.2.0,<0.3.0"' in pyproject
    assert '"chatenv' not in pyproject
    assert '"mkdocs-material>=9.5,<9.7"' in pyproject
    assert "add_tree_option" in cli
    assert '@click.group(name="chatword"' in cli
    assert '@add_tree_option(renderer_options={"root_name": "chatword"})' in cli
    assert "render_cli_tree" not in cli
    assert "_tree_callback" not in cli


def test_ci_checks_supported_pythons_installed_trees_and_distributions() -> None:
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")

    assert 'python-version: ["3.10", "3.11", "3.12"]' in workflow
    assert "chatword --version" in workflow
    assert "chatword --tree" in workflow
    assert "chatword --tree-brief" in workflow
    assert "python -m build" in workflow
    assert "python -m twine check dist/*" in workflow
    assert '"$RUNNER_TEMP/chatword-wheel/bin/python" -m pip install dist/*.whl' in workflow
    assert "mkdocs build --strict" in workflow


def test_public_docs_expose_full_and_brief_tree_commands() -> None:
    for path in (
        ROOT / "README.md",
        ROOT / "README.en.md",
        ROOT / "docs" / "index.md",
        ROOT / "docs" / "index.en.md",
        ROOT / "docs" / "quickstart.md",
        ROOT / "docs" / "quickstart.en.md",
        ROOT / "docs" / "cli-tree.md",
        ROOT / "docs" / "cli-tree.en.md",
    ):
        text = path.read_text(encoding="utf-8")
        assert "chatword --tree" in text, path
        assert "chatword --tree-brief" in text, path


def test_bilingual_cli_tree_docs_match_registered_full_and_brief_trees() -> None:
    expected = [
        render_click_tree(main, root_name="chatword"),
        render_click_tree(main, root_name="chatword", brief=True),
    ]

    for path in (ROOT / "docs" / "cli-tree.md", ROOT / "docs" / "cli-tree.en.md"):
        text = path.read_text(encoding="utf-8")
        assert "chatstyle.add_tree_option()" in text
        assert _text_blocks(path)[:2] == expected
