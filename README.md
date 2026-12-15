# Reference-Management-System
a reference management system Python CLI with web search API integration and local search and sorting algorithm implementations

## Features
The features that I thought of or feasible I plan to implement within this project's time constraint:
1. Show references: show all saved references
2. Add reference: add an article URL or search across the web
3. Find reference: search through saved references by title, category, format, or keyword
4. Sort: sort references by title, date, category, or format
5. Remove: remove reference from collection
6. Stats: display number of references saved, most category, etc

## Requirements
- `python` >= 3.11
- `pip` or `uv`
- other reqs listed under `[project.dependencies]` in `pyproject.toml`
>[!TIP]
Switch to `uv`, the fast Rust-based modern Python package and project manager alternative to `pip`. `uv` automatically creates and manages a virtual environment. Some of useful lifecycle `uv` commands: `uv add <pkg>` (adds a new dependency to `pyproject.toml`, `uv.lock`, `.venv`), `uv sync` (syncs `.venv` to the lockfile), `uv run <cmd>` (run a script/command inside the env, sync first) 

## Quickstart
For [usage](#usage) and [development](#development), the CLI will ensure the followings:
1. An isolated virtual env is created for the CLI app (stored in a central tools directory like ~/.local/share/uv/tools/ or ~/.local/pipx/venvs/), separate from the global Python and other projects.
2. Every dependency in pyproject.toml is installed into that env, strictly enforcing the version specified in `pyproject.toml`'s `[project.dependencies]`.
3. The Python version requirement in `pyproject.toml` is enforced. `uv` will even download the version automatically if not installed.
4. A wrapper executable is placed in the PATH (e.g., ~/.local/bin/refmgr), hard-wired to the virtual env's Python interpreter.

### Usage
| outcome | command with `uv` (Recommended) | command with `pipx` |
| --- | --- | --- |
| install in an virtual env and add binary to PATH (directly callable as `refmgr`) | `uv tool install .` | `pipx install .` |  
| build packages in temp env and run CLI (one-off) | `uv tool run --from . refmgr` <br>or<br> `uvx --from . refmgr` | `pipx run --spec . refmgr` |

Running `python -m refmgr` will work just as fine for one-off use.
>[!NOTE]
Since this CLI has not been published to PyPI (yet), specifying the source (with `--from`) is necessary when running `uv tool run` or its alias `uvx`. To source this CLI from the GitHub repo instead of the local folder copy `.`, use the repo's URL `git+https://github.com/marcellocv/reference-manager`, eg, `uv tool install git+https://github.com/marcellocv/reference-manager`

References
- [`uv` Using Tools](https://docs.astral.sh/uv/guides/tools/)

### Development
| outcome | command with `uv` (Recommended) | command with `pip`/`pipx` |
| --- | --- | --- |
| install in an virtual env with live edit changes | `uv pip install -e .`<br>or<br>`uv pip install -r pyproject.toml` | (macOS/Linux) `python -m venv .venv && .venv/bin/pip install -e .`<br>or<br>(Windows Powershell) `python -m venv .venv; .\.venv\Scripts\pip install -e .` |
| build packages in temp env and run CLI | `uv tool run --from . refmgr` <br>or<br> `uvx --from . refmgr` | `pipx run --spec . refmgr` |
| create `.venv` in project root, runs CLI with live edit changes (to run commands in the project env)  | `uv run refmgr` | N/A |

>[!NOTE]
The first `pip` command ensures `pip` is running inside a virtual env, since `pip install -e .` will by default attempt to install into the active env, which usually is the global (system or user) Python env.

References
- [`uv` Running Commands in Projects](https://docs.astral.sh/uv/concepts/projects/run/)
- [`pipx` Command Examples](https://pipx.pypa.io/latest/reference/examples.html)
- [installing a project in live/editable mode](https://pydevtools.com/handbook/explanation/what-is-an-editable-install/)
