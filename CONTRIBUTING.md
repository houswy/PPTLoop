# Contributing to PPTLoop

[简体中文](CONTRIBUTING.zh-CN.md) · [Project home](README.md)

We welcome a small reproducible deck, a clearer presentation technique, a test that catches a real export error, or a focused fix. Start with a [bug report](https://github.com/houswy/PPTLoop/issues/new/choose) if the behavior or expected outcome needs discussion. A self-contained fix can go directly to a pull request.

## Before sharing a file

Use synthetic or public material you have permission to share. Check slide notes, hidden slides, embedded workbooks, metadata, personal paths and screenshots. Do not include API keys, private decks or original third-party assets without permission. Cite the relevant source, describe what was adapted, and disclose your relationship to any linked project.

## Test a change

Run from the repository root. Standard-library checks support Python 3.9 and newer. The Pillow test skips when the library is unavailable.

```bash
python3 -B -S skills/ppt-workflow/scripts/test_checks.py -v
```

For integration tests, use Python 3.12 or newer in a virtual environment. Windows users can substitute the virtual environment's `Scripts/python.exe` for `.venv/bin/python`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r tests/requirements.txt
.venv/bin/python -B skills/ppt-workflow/scripts/test_checks.py -v
.venv/bin/python -B -m unittest discover -s tests -v
```

The file tests build PPTX and PDF samples in temporary directories. No model key, Office installation or network access is required after installing the dependencies.

## Pull requests

1. Start from the latest `main` and use a separate branch.
2. Describe the observed behavior and the result the audience or operator needs. Include a failing case and a nearby positive control for changes to the checker.
3. Preserve the standard-library path. Keep new optional checks explicit and document both their coverage and their limits.
4. Update the corresponding English and Chinese guides. For workflow changes, try two contrasting presentations. Include the original task, what changed and a before/after export when the change affects layout.
5. Report the exact tests you ran, the renderer if relevant, and anything still unverified. Review the full diff, including AI-assisted changes, before submitting.

Original project contributions are distributed under the repository's [MIT license](LICENSE). Record third-party sources in the [credits](ACKNOWLEDGMENTS.md).
