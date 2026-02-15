from __future__ import annotations

import sys
from pathlib import Path


def setup_package_import() -> None:
    """Add parent directory to sys.path for direct script execution."""
    parent = Path(__file__).resolve().parents[1]
    if str(parent) not in sys.path:
        sys.path.append(str(parent))
