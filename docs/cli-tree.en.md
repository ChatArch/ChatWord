# CLI Tree

The tree lists only implemented commands. Planned capabilities are not presented as callable interfaces. The block below is the current `chatword --tree` output.

```text
chatword # Task-oriented Word and PDF workflows for ChatArch
├── --help # Show this message and exit
├── --version # Show the version and exit
├── --tree # Print the registered command tree
├── inspect [PATH] [--json] [-i] [-I] # Inspect a Word or PDF file before deeper processing
└── extract [PATH] [--output OUTPUT] [--force] [-i] [-I] # Extract plain text from a supported document
```

## Top-level entries

| Entry | Status | Purpose |
| --- | --- | --- |
| `--help` | Implemented | Show commands and options |
| `--version` | Implemented | Show the package version |
| `--tree` | Implemented | Print the real command tree from the current Click registry |

## Document commands

<div class="grid cards" markdown>

-   **`inspect`**

    ---

    Inspect `.docx`, `.pdf`, legacy `.doc`, or unknown extensions. Supports human-readable output and `--json`.

-   **`extract`**

    ---

    Extract text from `.docx` or `.pdf`. Supports stdout, `-o` file output, and explicit `--force`.

</div>

## Input contract

- A missing `PATH` is recoverable: `-i` may prompt when a TTY is available.
- `-I` disables prompting for agents, CI, and shell automation.
- `inspect --json` is the machine-readable metadata surface; `extract` uses stdout or an explicit file.

## Update rule

When commands change, update CLI help/tree tests, this runtime readback, the capability map, and the README command summary together.
