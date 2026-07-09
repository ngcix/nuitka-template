#!/usr/bin/env python3
"""
Fallback build with PyInstaller.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import timedelta
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "build" / "dist"
ENTRY = ROOT / "src" / "main.py"
RESOURCES = ROOT / "resources"
APP_NAME = "MyApp"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--onefile", action="store_true")
    args = parser.parse_args()

    start = time.perf_counter()
    print(f"📦 PyInstaller building {APP_NAME}...")

    pyinstaller_args = [
        str(ENTRY),
        "--onefile" if args.onefile else "--onedir",
        f"--name={APP_NAME}",
        f"--distpath={DIST}",
        f"--workpath={ROOT / 'build' / 'work'}",
        f"--specpath={ROOT / 'build'}",
        "--clean",
        "-y",
        # Include source
        f"--hidden-import=src",
        f"--hidden-import=src.core",
        f"--hidden-import=src.core.engine",
        f"--hidden-import=src.utils",
        f"--hidden-import=src.utils.helpers",
    ]

    # Icon
    icon = RESOURCES / "app.ico"
    if icon.exists():
        pyinstaller_args.append(f"--icon={icon}")

    # Resources
    if RESOURCES.exists():
        pyinstaller_args.append(f"--add-data={RESOURCES}{os.pathsep}resources")

    PyInstaller.__main__.run(pyinstaller_args)

    elapsed = timedelta(seconds=int(time.perf_counter() - start))
    print(f"✅ Done in {elapsed}")


if __name__ == "__main__":
    main()
