"""Load the ARX A5 SDK from ``SLOBOT_ARX_A5_ROOT`` or a sibling ``../A5`` checkout."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def a5_root() -> Path:
    if env_root := os.environ.get("SLOBOT_ARX_A5_ROOT"):
        return Path(env_root).expanduser().resolve()

    repo_root = Path(__file__).resolve().parents[4]
    sibling = (repo_root / ".." / "A5").resolve()
    if sibling.is_dir():
        return sibling

    raise RuntimeError(
        "ARX A5 SDK not found. Clone and build it, then export SLOBOT_ARX_A5_ROOT:\n"
        "  git clone https://github.com/ARXroboticsX/A5.git ../A5\n"
        "  cd ../A5 && ./build.sh\n"
        "  export SLOBOT_ARX_A5_ROOT=$(pwd)"
    )


def setup_a5_environment() -> Path:
    """Add the A5 repo and native libraries to the import/runtime path."""
    root = a5_root()
    root_str = str(root)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)

    lib_dir = root / "bimanual" / "api" / "arx_r5_src"
    api_dir = root / "bimanual" / "api"
    lib_paths = [str(lib_dir), str(api_dir)]
    current = os.environ.get("LD_LIBRARY_PATH", "").split(os.pathsep)
    missing = [path for path in lib_paths if path not in current]
    if missing:
        os.environ["LD_LIBRARY_PATH"] = os.pathsep.join(
            [*missing, os.environ.get("LD_LIBRARY_PATH", "")]
        )
        os.execv(sys.executable, [sys.executable, *sys.argv])

    return root
