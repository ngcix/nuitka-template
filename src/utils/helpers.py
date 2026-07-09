"""Utility functions."""

import sys
from pathlib import Path


def get_base_path() -> Path:
    """Get base path - works for both dev and frozen exe."""
    if getattr(sys, "frozen", False):
        # Running as compiled
        return Path(sys.executable).parent
    # Running as script
    return Path(__file__).resolve().parent.parent.parent


def get_resource_path(relative: str) -> Path:
    """Get path to bundled resource file."""
    base = get_base_path()
    return base / "resources" / relative
