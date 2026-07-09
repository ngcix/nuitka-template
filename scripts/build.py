#!/usr/bin/env python3
"""
Build executable with Nuitka.
"""
from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import timedelta
from pathlib import Path

# ── Paths ──────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BUILD = ROOT / "build"
DIST = BUILD / "dist"
ENTRY = SRC / "main.py"
RESOURCES = ROOT / "resources"

APP_NAME = "MyApp"
IS_WIN = platform.system() == "Windows"
EXE = ".exe" if IS_WIN else ""


def clean() -> None:
    """Remove previous build artifacts."""
    print("🧹 Cleaning...")
    for pattern in ["build", "*.build", "*.dist", "*.onefile-build"]:
        for p in ROOT.glob(pattern):
            if p.is_dir():
                shutil.rmtree(p)
                print(f"   removed {p.name}/")
    DIST.mkdir(parents=True, exist_ok=True)


def run_cython_compile() -> None:
    """Optional: compile .py → .so/.pyd with Cython first."""
    print("🔧 Cython compiling core modules...")
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_cython.py")],
        check=True,
        cwd=ROOT,
    )


def build_nuitka(*, onefile: bool = False, debug: bool = False) -> Path:
    """Build with Nuitka."""
    cmd = [sys.executable, "-m", "nuitka"]

    # ── Mode ───────────────────────────────────────
    cmd.append("--onefile" if onefile else "--standalone")
    cmd.append(f"--output-dir={DIST}")
    cmd.append(f"--output-filename={APP_NAME}{EXE}")

    # ── Include source package ─────────────────────
    cmd.append("--include-package=src")

    # ── Resources ──────────────────────────────────
    if RESOURCES.exists():
        cmd.append(f"--include-data-dir={RESOURCES}=resources")

    # ── Compiler ───────────────────────────────────
    jobs = os.cpu_count() or 4
    cmd.append(f"--jobs={jobs}")

    if IS_WIN:
        # MSVC nếu có, không thì Nuitka tự download MinGW64
        cmd.append("--assume-yes-for-downloads")
        icon = RESOURCES / "app.ico"
        if icon.exists():
            cmd.append(f"--windows-icon-from-ico={icon}")
        cmd.extend([
            f"--product-name={APP_NAME}",
            "--product-version=1.0.0",
        ])
    else:
        if shutil.which("clang"):
            cmd.append("--clang")

    # ── Optimization ───────────────────────────────
    if not debug:
        cmd.append("--lto=yes")
        cmd.append("--python-flag=no_docstrings")
        cmd.append("--python-flag=no_asserts")
        cmd.append("--python-flag=-OO")

    # ── Anti-bloat ─────────────────────────────────
    cmd.append("--enable-plugin=anti-bloat")
    cmd.append("--noinclude-pytest-mode=nofollow")
    cmd.append("--noinclude-setuptools-mode=nofollow")

    # ── Cleanup ────────────────────────────────────
    cmd.append("--remove-output")

    # ── Debug ──────────────────────────────────────
    if debug:
        cmd.append("--debug")
        cmd.append(f"--report={BUILD / 'report.xml'}")

    # ── Entry point (MUST be last) ─────────────────
    cmd.append(str(ENTRY))

    # Print & run
    print(f"⚡ Nuitka building ({'onefile' if onefile else 'standalone'})...")
    print(f"   Entry: {ENTRY.relative_to(ROOT)}")
    print(f"   Jobs:  {jobs}")
    print()

    subprocess.run(cmd, check=True, cwd=ROOT)

    # Find output
    return DIST / f"{APP_NAME}{EXE}"


def main() -> None:
    parser = argparse.ArgumentParser(description=f"Build {APP_NAME}")
    parser.add_argument("--onefile", action="store_true", help="Single executable")
    parser.add_argument("--debug", action="store_true", help="Debug build")
    parser.add_argument("--cython", action="store_true", help="Cython compile first")
    args = parser.parse_args()

    start = time.perf_counter()

    print(f"""
╔═══════════════════════════════════════╗
║   🚀 Building {APP_NAME:<22} ║
║   Mode: {'onefile' if args.onefile else 'standalone':<28} ║
╚═══════════════════════════════════════╝
    """)

    clean()

    if args.cython:
        run_cython_compile()

    output = build_nuitka(onefile=args.onefile, debug=args.debug)

    elapsed = timedelta(seconds=int(time.perf_counter() - start))

    print(f"""
╔═══════════════════════════════════════╗
║   ✅ Build complete                   ║
║   Output: {str(output.name):<26} ║
║   Time:   {str(elapsed):<26} ║
╚═══════════════════════════════════════╝
    """)


if __name__ == "__main__":
    main()
