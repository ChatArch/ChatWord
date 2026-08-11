"""CLI entrypoint for chatword."""

from __future__ import annotations

import json
from pathlib import Path

import click
from chatstyle import (
    CommandField,
    CommandSchema,
    add_interactive_option,
    render_success,
    resolve_command_inputs,
)

from chatword import __version__


INSPECT_SCHEMA = CommandSchema(
    name="inspect",
    fields=(CommandField("path", prompt="document path", required=True),),
)
EXTRACT_SCHEMA = CommandSchema(
    name="extract",
    fields=(CommandField("path", prompt="document path", required=True),),
)


def _resolve_document_path(
    schema: CommandSchema,
    path: Path | None,
    interactive: bool | None,
    usage: str,
) -> Path:
    values = resolve_command_inputs(
        schema=schema,
        provided={"path": path},
        interactive=interactive,
        usage=usage,
    )
    resolved = Path(values["path"]).expanduser()
    if not resolved.exists():
        raise click.ClickException(f"document not found: {resolved}")
    if not resolved.is_file():
        raise click.ClickException(f"document path is not a file: {resolved}")
    return resolved


def _format_metavar(name: str) -> str:
    return name.replace("_", "-").upper()


def _format_argument(param: click.Argument) -> str:
    metavar = _format_metavar(param.name or "ARG")
    if param.nargs != 1:
        metavar = f"{metavar}..."
    return f"[{metavar}]" if not param.required else metavar


def _format_option(param: click.Option) -> str:
    def preferred_flag(options: list[str]) -> str:
        return next(
            (opt for opt in options if opt.startswith("-") and not opt.startswith("--")),
            next((opt for opt in options if opt.startswith("--")), options[0]),
        )

    if param.is_flag and param.secondary_opts:
        return f"{preferred_flag(param.opts)} | {preferred_flag(param.secondary_opts)}"
    option = next((opt for opt in param.opts if opt.startswith("--")), param.opts[0])
    if param.is_flag or param.flag_value is not None:
        return option
    return f"{option} {_format_metavar(param.name or 'VALUE')}"


def _command_signature(name: str, command: click.Command) -> str:
    parts = [name]
    for param in command.params:
        if isinstance(command, click.Group) and isinstance(param, click.Option):
            continue
        if isinstance(param, click.Argument):
            parts.append(_format_argument(param))
        elif isinstance(param, click.Option) and not getattr(param, "hidden", False):
            parts.append(f"[{_format_option(param)}]")
    return " ".join(parts)


def _command_help(command: click.Command) -> str:
    return (command.short_help or command.help or "").strip().rstrip(".")


def _group_items(group: click.Group) -> list[tuple[str, str | click.Command]]:
    items: list[tuple[str, str | click.Command]] = []
    if group is main:
        items.extend(
            [
                ("--help", "Show this message and exit"),
                ("--version", "Show the version and exit"),
                ("--tree", "Print the registered command tree"),
            ]
        )
    for param in group.params:
        if isinstance(param, click.Option) and not getattr(param, "hidden", False):
            opts = set(param.opts)
            if "--help" in opts or "--version" in opts or "--tree" in opts:
                continue
            items.append((_format_option(param), param.help or ""))
    for name, command in group.commands.items():
        if command.hidden:
            continue
        items.append((name, command))
    return items


def render_cli_tree(root: click.Group | None = None) -> str:
    """Render the registered Click command tree for `chatword --tree`."""
    if root is None:
        root = main
    lines = [f"{root.name or 'chatword'} # {_command_help(root)}"]

    def walk(items: list[tuple[str, str | click.Command]], prefix: str = "") -> None:
        for index, (name, entry) in enumerate(items):
            connector = "└── " if index == len(items) - 1 else "├── "
            child_prefix = prefix + ("    " if index == len(items) - 1 else "│   ")
            if isinstance(entry, click.Command):
                signature = _command_signature(name, entry)
                help_text = _command_help(entry)
                lines.append(
                    f"{prefix}{connector}{signature} # {help_text}"
                    if help_text
                    else f"{prefix}{connector}{signature}"
                )
                if isinstance(entry, click.Group):
                    walk(_group_items(entry), child_prefix)
            else:
                lines.append(
                    f"{prefix}{connector}{name} # {entry}"
                    if entry
                    else f"{prefix}{connector}{name}"
                )

    walk(_group_items(root))
    return "\n".join(lines)


def _tree_callback(context: click.Context, _param: click.Parameter, value: bool) -> None:
    if not value or context.resilient_parsing:
        return
    if not isinstance(context.command, click.Group):
        raise click.ClickException("--tree is only available on command groups")
    click.echo(render_cli_tree(context.command))
    context.exit()


@click.group(name="chatword", context_settings={"help_option_names": ["-h", "--help"]})
@click.option(
    "--tree",
    is_flag=True,
    is_eager=True,
    expose_value=False,
    callback=_tree_callback,
    help="Print the registered command tree and exit.",
)
@click.version_option(__version__, prog_name="chatword")
def main() -> None:
    """Task-oriented Word and PDF workflows for ChatArch."""


@main.command("inspect")
@click.argument(
    "path",
    required=False,
    type=click.Path(dir_okay=False, path_type=Path),
)
@click.option("--json", "as_json", is_flag=True, help="Print machine-readable JSON.")
@add_interactive_option
def inspect_command(path: Path | None, as_json: bool, interactive: bool | None) -> None:
    """Inspect a Word or PDF file before deeper processing."""

    from chatword.document import ChatWordError, inspect_document

    resolved_path = _resolve_document_path(
        INSPECT_SCHEMA,
        path,
        interactive,
        "Usage: chatword inspect [PATH]",
    )
    try:
        info = inspect_document(resolved_path)
    except ChatWordError as exc:
        raise click.ClickException(str(exc)) from exc
    if as_json:
        click.echo(json.dumps(info.to_dict(), ensure_ascii=False, indent=2))
        return

    click.echo(f"path: {info.path}")
    click.echo(f"kind: {info.kind}")
    click.echo(f"suffix: {info.suffix or 'none'}")
    click.echo(f"size_bytes: {info.size_bytes}")
    click.echo(f"parser: {info.parser}")
    for key, value in info.details.items():
        click.echo(f"{key}: {value}")
    if info.warning:
        click.echo(f"warning: {info.warning}")


@main.command()
@click.argument(
    "path",
    required=False,
    type=click.Path(dir_okay=False, path_type=Path),
)
@click.option(
    "-o",
    "--output",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Write extracted plain text to a file instead of stdout.",
)
@click.option("--force", is_flag=True, help="Allow replacing an existing output file.")
@add_interactive_option
def extract(
    path: Path | None,
    output: Path | None,
    force: bool,
    interactive: bool | None,
) -> None:
    """Extract plain text from a supported document."""

    from chatword.document import ChatWordError, extract_text

    resolved_path = _resolve_document_path(
        EXTRACT_SCHEMA,
        path,
        interactive,
        "Usage: chatword extract [PATH] [-o OUTPUT] [--force]",
    )
    if output is not None:
        output = output.expanduser()
        if output.resolve() == resolved_path.resolve():
            raise click.ClickException("output path must not be the input document")
        if output.exists() and not force:
            raise click.ClickException(f"output file already exists: {output}; use --force to replace it")

    try:
        text = extract_text(resolved_path)
    except ChatWordError as exc:
        raise click.ClickException(str(exc)) from exc

    if output is None:
        click.echo(text, nl=False)
        return

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    render_success(f"Extracted text to {output}")


if __name__ == "__main__":
    main()
