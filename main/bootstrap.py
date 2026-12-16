import logging
import importlib.metadata as meta
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

# ========= AI-assisted ==========

__all__ = [
    "bootstrap", "HAS_SEMANTIC_EXTRA"
]

# ROOT = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[1] # refmgr/main -> refmgr
HAS_UV = bool(shutil.which("uv"))

log_path = ROOT / "app.log"
logging.basicConfig(
    filename=log_path, level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
)
# Create a module-level logger instead of calling logging.info() directly
logger = logging.getLogger(__name__)
logger.info(f"has UV: {HAS_UV}")

def __ensure_venv(venv_dir: Path = ROOT/".venv"):
    """Create .venv if missing and re-run the current script inside it"""
    # The official, cross-platform way to detect if Python is running in a virtual environment
    if sys.prefix != sys.base_prefix:
        logger.info("already running inside a virtual env in `.venv`")
        return

    if not venv_dir.exists():
        # `uv` omits `pip` by default in an venv, so ensure `pip` is included using `--seed`
        cmd = ["uv", "venv", "--seed", str(venv_dir)] if HAS_UV else [sys.executable, "-m", "venv", str(venv_dir)]
        subprocess.run(cmd, check=True)
        logger.info(f"created a virtual env using {'`uv venv`' if HAS_UV else '`python -m venv .venv`'}")

    # `os.name == "nt"` is true if the OS is Windows
    py = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    # Replaces the current global Python process with the .venv Python interpreter, passing all CLI flags, in other words, this switches execution to .venv/bin/python (or .venv\Scripts\python.exe on Windows)

    sys.exit(subprocess.run([str(py), *sys.argv]))



# `[build-system]` required in `pyproject.toml`
def __install(pkgs: list[str] = [], pyproject: Path = ROOT/"pyproject.toml"):
    """Install all project dependencies directly from pyproject.toml using uv or pip.
    Or specify the package name(s) to install.
    """
    uv_install = ["-r", str(pyproject)] if not pkgs else pkgs
    pip_install = ["-e", str(pyproject.parent)] if not pkgs else pkgs
    cmd = (
        ["uv", "pip", "install", "--python", sys.executable, *uv_install]
        if HAS_UV else [sys.executable, "-m", "pip", "install", *pip_install]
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


def has_packages(names: list[str]) -> bool:
    for name in names:
        # check for the absence of any of the pkgs
        if importlib.util.find_spec(name) is None:
            return False
    return True # only if all pkgs listed are present

HAS_SEMANTIC_EXTRA = has_packages(["fastembed"])



def bootstrap():
    """Orchestrate the entire app startup: ensure virtual environment and verify all project dependencies"""

    __ensure_venv()

    if bad_deps := __get_bad_deps("refmgr"):
        if input(f"Install/upgrade {', '.join(f"'{d}'" for d in bad_deps)}? [y/N]: ").lower() == "y":
            if not HAS_UV and input("(RECOMMENDED) install `uv`, a fast Rust-based Python package and project manager alternative to `pip` to install the dependencies? [y/N]: ") == "y":
                subprocess.run([sys.executable, "-m", "pip", "install", "uv"], check=True)
            __install()
        else:
            sys.exit(f"Required dependencies {', '.join(f"'{d}'" for d in bad_deps)} missing.")
