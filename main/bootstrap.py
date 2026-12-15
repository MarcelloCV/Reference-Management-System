import stat
import importlib.metadata as meta
import os
from pathlib import Path
import shutil
import subprocess
import sys

# ROOT = Path(__file__).resolve().parent
ROOT = Path.cwd()
HAS_UV = bool(shutil.which("uv"))

def __ensure_venv(venv_dir: Path = ROOT/".venv"):
    """Create .venv if missing and re-run the current script inside it"""
    # The official, cross-platform way to detect if Python is running in a virtual environment
    if sys.prefix != sys.base_prefix:
        return

    if not venv_dir.exists():
        # `uv` omits `pip` by default in an venv, so ensure `pip` is included using `--seed`
        cmd = ["uv", "venv", "--seed", str(venv_dir)] if HAS_UV else [sys.executable, "-m", "venv", str(venv_dir)]
        subprocess.run(cmd, check=True)

    # `os.name == "nt"` is true if the OS is Windows
    py = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    # Replaces the current global Python process with the .venv Python interpreter, passing all CLI flags, in other words, this switches execution to .venv/bin/python (or .venv\Scripts\python.exe on Windows)
    sys.exit(subprocess.run([str(py), *sys.argv]))



# `[build-system]` required in `pyproject.toml`
def __install(pyproject: Path = ROOT/"pyproject.toml"):
    """Install all project dependencies directly from pyproject.toml using uv or pip."""
    cmd = (
        ["uv", "pip", "install", "--python", sys.executable, "-r", str(pyproject)]
        if HAS_UV else [sys.executable, "-m", "pip", "install", "-e", str(pyproject.parent)]
    )
    subprocess.run([*cmd], check=True)


def __get_bad_deps(dist_name: str) -> list[str]:
    """Return installed distribution dependencies that are missing or fail version specs."""
    try:
        from packaging.requirements import Requirement
    except ModuleNotFoundError:
        __install(["packaging"])
        from packaging.requirements import Requirement

    deps = meta.requires(dist_name) or []
    bad_deps = []

    for dep in deps:
        req = Requirement(dep)

        # Skip optional extras (e.g., '; extra == "dev"') and OS-specific markers that don't apply
        if req.marker and not req.marker.evaluate({"extra": ""}):
            continue

        try:
            ver = meta.version(req.name)
            if req.specifier and not req.specifier.contains(ver, prereleases=True):
                bad_deps.append(dep)
        except meta.PackageNotFoundError:
            bad_deps.append(dep)

    return bad_deps



def bootstrap():
    """Orchestrate the entire app startup: virtual environment and verify all project dependencies"""

    print("has UV: ", HAS_UV)
    print("root: ", ROOT)
    __ensure_venv()

    print("running inside a virtual environment using `.venv`")

    if not HAS_UV and input("(OPTIONAL) install `uv`, a fast Rust-based Python package and project manager alternative to `pip`? [y/N]: ") == "y":
        subprocess.run([sys.executable, "-m", "pip", "install", "uv"], check=True)

    if bad_deps := __get_bad_deps("refmgr"):
        if input(f"Install/upgrade {', '.join(f"'{d}'" for d in bad_deps)}? [y/N]: ").lower() == "y":
            __install(bad_deps)
        else:
            sys.exit(f"Required dependencies {', '.join(f"'{d}'" for d in bad_deps)} missing.")
