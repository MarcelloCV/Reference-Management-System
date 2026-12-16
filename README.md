# Reference-Management-System
A reference management system Python CLI with web search and scraping API integration and local search and sorting algorithm implementations.

## Features
![Status: Subject to Change](https://img.shields.io/badge/Status-Subject%20to%20Change-yellow)
The features that I thought of and are feasible to implement within this project's time constraint:
1. Search: search references across the web (by query, categories, and limit)
2. Save: save references from the last search (by ids)
3. List: list saved references (sort by a field)
4. Find: find saved references (by query, SQL Where clauses, phrases)
5. Enrich: enrich the references with metadata from web scraping the pages (by ids)
6. Tag: Assign tag(s) to references (by ids, and tags)
7. Delete: delete references from collection (by ids)
>[!NOTE]
Features listed might be changed, removed, or expanded in the upcoming releases with the semantic versioning.

## Requirements
- `python` >= 3.11
- `pip` or `uv`
- other reqs listed under `[project.dependencies]` in `pyproject.toml` (auto-resolved by the package manager using the commands in [usage](#usage) and [development](#development))
>[!TIP]
Switch to `uv` (install using `pip install uv`), the fast Rust-based modern Python package and project manager alternative to `pip`. `uv` auto creates and manages the virtual environment. Some of essential lifecycle `uv` commands I often use: `uv add <pkg>` (adds a new dependency to `pyproject.toml`, `uv.lock`, `.venv`), `uv sync` (syncs `.venv` to the lockfile), `uv run <cmd>` (run a script/command inside the env, sync first) 

## Quickstart
For any method to run the CLI, the CLI will ensure the followings:
1. An isolated virtual env is created for the CLI app (stored in a central dir like ~/.local/share/uv/tools/ or in the project dir) separate from the global Python and other projects, where every dependency in pyproject.toml `[project.dependencies]` is installed into with the versions specified, including Python itself (`uv` will even download the version automatically if not installed)
2. A wrapper executable is placed in the PATH (e.g., ~/.local/bin/refmgr), hard-wired to the virtual env's Python interpreter.

### Usage
![Status: Subject to Change](https://img.shields.io/badge/Status-Subject%20to%20Change-yellow)
>[!TIP]
To use this CLI without downloading manually, use the repo URL (git+https://github.com/marcellocv/reference-manager), using `uv`:
  - Install and run: `uv tool install "refmgr @ git+https://github.com/marcellocv/reference-manager"`
  - Run without installing: `uv tool run --from "refmgr @ git+https://github.com/marcellocv/reference-manager" refmgr`

>[!NOTE]
(Optional but recommended) To enable hybrid with semantic search, specify the package with extra `[semantic]` as `"refmgr[semantic] @ ..."` or (if manual) `.[semantic]` to install extra dependencies

Alternatively, if you wish to download manually, run `git clone https://github.com/MarcelloCV/Reference-Management-System` or download to your local workspace, then run `cd Reference-Management-System`
| outcome | command with `uv` (Recommended) | command with `pipx` |
| --- | --- | --- |
| install in a central virtual env and add binary to PATH (directly callable as `refmgr`) | `uv tool install .` | `pipx install .` |  
| build packages in temp env and run CLI (one-off) | `uv tool run --from . refmgr` <br>or<br> `uvx --from . refmgr` | `pipx run --spec . refmgr` |

Running `python -m refmgr` will work just as fine for one-off use.
>[!NOTE]
Since this CLI has not been published to PyPI (yet), specifying the source (with `--from`) is necessary when running `uv tool run` or its alias `uvx`. 

References
- [`uv` Using Tools](https://docs.astral.sh/uv/guides/tools/)

### Development
![Status: Subject to Change](https://img.shields.io/badge/Status-Subject%20to%20Change-yellow)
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
