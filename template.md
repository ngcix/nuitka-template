

# Python Build Template - Đơn Giản & Thực Tế

## Phân tích repo reference

Repo `cython-and-pyinstaller-build-template` dùng **Cython + PyInstaller** combo. Mình sẽ làm template tương tự nhưng nâng cấp lên **Nuitka** (hoặc giữ option PyInstaller) và tổ chức gọn hơn.

---

## Cấu trúc Template

```
python-build-template/
│
├── src/                        # Source code
│   ├── __init__.py
│   ├── main.py                 # Entry point
│   ├── core/
│   │   ├── __init__.py
│   │   └── engine.py           # Business logic mẫu
│   └── utils/
│       ├── __init__.py
│       └── helpers.py
│
├── scripts/
│   ├── build.py                # Build script chính (Nuitka)
│   ├── build_pyinstaller.py    # Fallback PyInstaller
│   └── build_cython.py         # Cython compile (optional layer)
│
├── resources/                  # Static files đi kèm exe
│   └── app.ico
│
├── pyproject.toml              # Dependencies & project metadata
├── Makefile                    # Shortcut commands
├── .gitignore
└── README.md
```

---

## Từng file chi tiết

### 📄 `src/__init__.py`

```python
__version__ = "1.0.0"
__app_name__ = "MyApp"
```

### 📄 `src/main.py`

```python
"""Application entry point."""

from src.core.engine import Engine


def main() -> None:
    engine = Engine()
    result = engine.run("Hello from built executable!")
    print(result)

    # Keep console open
    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
```

### 📄 `src/core/__init__.py`

```python
```

### 📄 `src/core/engine.py`

```python
"""Core business logic - đây là file bạn muốn bảo vệ nhất."""

import hashlib
import platform
from datetime import datetime


class Engine:
    """Sample engine demonstrating protected logic."""

    def __init__(self) -> None:
        self._start_time = datetime.now()

    def run(self, message: str) -> str:
        info = self._collect_info()
        checksum = self._compute_checksum(message)

        lines = [
            "=" * 50,
            f"  {message}",
            "=" * 50,
            f"  System:    {info['system']}",
            f"  Python:    {info['python']}",
            f"  Time:      {info['time']}",
            f"  Checksum:  {checksum[:16]}...",
            "=" * 50,
        ]
        return "\n".join(lines)

    def _collect_info(self) -> dict[str, str]:
        return {
            "system": f"{platform.system()} {platform.machine()}",
            "python": platform.python_version(),
            "time": self._start_time.strftime("%Y-%m-%d %H:%M:%S"),
        }

    def _compute_checksum(self, data: str) -> str:
        return hashlib.sha256(data.encode()).hexdigest()
```

### 📄 `src/utils/__init__.py`

```python
```

### 📄 `src/utils/helpers.py`

```python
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
```

---

## Build Scripts

### 📄 `scripts/build.py` — Nuitka (chính)

```python
#!/usr/bin/env python3
"""
Build executable with Nuitka.

Usage:
    python scripts/build.py
    python scripts/build.py --onefile
    python scripts/build.py --debug
    python scripts/build.py --cython     # Cython compile trước, rồi Nuitka

Prerequisites:
    pip install nuitka ordered-set
    # Windows: cần Visual Studio Build Tools hoặc MinGW64
    # Linux:   sudo apt install gcc g++ python3-dev
    # macOS:   xcode-select --install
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
    if onefile:
        return DIST / f"{APP_NAME}{EXE}"
    else:
        return DIST / f"{APP_NAME}{EXE}"  # inside .dist folder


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
```

### 📄 `scripts/build_pyinstaller.py` — Fallback

```python
#!/usr/bin/env python3
"""
Fallback build with PyInstaller.

Usage:
    python scripts/build_pyinstaller.py
    python scripts/build_pyinstaller.py --onefile

Prerequisites:
    pip install pyinstaller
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
```

### 📄 `scripts/build_cython.py` — Cython layer

```python
#!/usr/bin/env python3
"""
Compile .py → .so/.pyd with Cython (extra protection layer).
Chỉ compile những module chứa logic quan trọng.

Usage:
    python scripts/build_cython.py

Prerequisites:
    pip install cython setuptools
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

# ── Modules cần compile ───────────────────────────────
# Chỉ compile business logic, KHÔNG compile __init__.py, main.py
TARGETS = [
    SRC / "core" / "engine.py",
    SRC / "utils" / "helpers.py",
]


def main() -> None:
    try:
        from Cython.Build import cythonize
    except ImportError:
        print("❌ Cần cài Cython: pip install cython")
        sys.exit(1)

    print("🔧 Cython compiling...")

    for target in TARGETS:
        if not target.exists():
            print(f"   ⚠️  Skip (not found): {target.name}")
            continue

        print(f"   Compiling: {target.relative_to(ROOT)}")

        # Cython compile
        from setuptools import setup, Extension

        ext = Extension(
            name=target.stem,
            sources=[str(target)],
        )

        # Build in-place
        setup(
            ext_modules=cythonize(
                [ext],
                compiler_directives={
                    "language_level": "3",
                    "boundscheck": False,
                    "wraparound": False,
                },
            ),
            script_args=[
                "build_ext",
                "--inplace",
                f"--build-lib={target.parent}",
                f"--build-temp={ROOT / 'build' / 'cython_temp'}",
            ],
        )

        # Remove .c file generated by Cython
        c_file = target.with_suffix(".c")
        if c_file.exists():
            c_file.unlink()

    # Cleanup build artifacts
    temp = ROOT / "build" / "cython_temp"
    if temp.exists():
        shutil.rmtree(temp)

    print("✅ Cython compile done")


if __name__ == "__main__":
    main()
```

---

## Config files

### 📄 `pyproject.toml`

```toml
[project]
name = "my-app"
version = "1.0.0"
requires-python = ">=3.10"
dependencies = []

[project.optional-dependencies]
build-nuitka = [
    "nuitka>=2.0",
    "ordered-set>=4.1",
]
build-pyinstaller = [
    "pyinstaller>=6.0",
]
build-cython = [
    "cython>=3.0",
    "setuptools>=70.0",
]
# All build tools
build = [
    "nuitka>=2.0",
    "ordered-set>=4.1",
    "pyinstaller>=6.0",
    "cython>=3.0",
    "setuptools>=70.0",
]
```

### 📄 `Makefile`

```makefile
.PHONY: build build-onefile build-pyinstaller build-cython clean run

# ── Nuitka ─────────────────────────────
build:                  ## Build standalone (folder)
	python scripts/build.py

build-onefile:          ## Build single executable
	python scripts/build.py --onefile

build-protected:        ## Cython + Nuitka combo
	python scripts/build.py --cython

# ── Fallback ───────────────────────────
build-pyinstaller:      ## Build with PyInstaller
	python scripts/build_pyinstaller.py

# ── Utility ────────────────────────────
run:                    ## Run from source
	python -c "from src.main import main; main()"

clean:                  ## Clean all build artifacts
	rm -rf build/ dist/ *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	find . -name "*.pyd" -delete 2>/dev/null || true
	find . -name "*.so" -delete 2>/dev/null || true
	find . -name "*.c" -not -path "./.git/*" -delete 2>/dev/null || true

help:                   ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?##' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-22s\033[0m %s\n", $$1, $$2}'
```

### 📄 `.gitignore`

```gitignore
# Build
build/
dist/
*.build/
*.dist/
*.onefile-build/
*.spec
*.egg-info/

# Cython
*.c
*.so
*.pyd
*.pyo

# Python
__pycache__/
*.pyc
.env

# IDE
.vscode/
.idea/
```

### 📄 `README.md`

````markdown
# Python Build Template

Minimal template for building Python → executable with code protection.

## Quick Start

```bash
# 1. Install build tool (chọn 1)
pip install nuitka ordered-set    # Recommended
pip install pyinstaller           # Fallback

# 2. Build
python scripts/build.py           # Nuitka standalone
python scripts/build.py --onefile # Nuitka single file
python scripts/build.py --cython  # Cython + Nuitka (max protection)

# 3. Output
./build/dist/MyApp               # Linux/Mac
./build/dist/MyApp.exe           # Windows
```

## Build Options

| Command | Tool | Output | Protection | Speed |
|---|---|---|---|---|
| `make build` | Nuitka | folder | ⭐⭐⭐⭐ | Fast startup |
| `make build-onefile` | Nuitka | single exe | ⭐⭐⭐⭐ | Slower startup |
| `make build-protected` | Cython+Nuitka | folder | ⭐⭐⭐⭐⭐ | Fast startup |
| `make build-pyinstaller` | PyInstaller | folder | ⭐⭐ | Fast startup |

## Structure

```
src/                    # Your code here
├── main.py             # Entry point
├── core/engine.py      # Business logic
└── utils/helpers.py    # Utilities

scripts/
├── build.py            # Nuitka build (primary)
├── build_pyinstaller.py # PyInstaller fallback
└── build_cython.py     # Cython pre-compile
```
````

---

## Tổng kết so sánh với repo reference

```
┌─────────────────────────┬──────────────────────┬──────────────────────┐
│                         │ Repo reference       │ Template này         │
├─────────────────────────┼──────────────────────┼──────────────────────┤
│ Build tool chính        │ PyInstaller          │ Nuitka               │
│ Code protection         │ Cython               │ Cython + Nuitka      │
│ Config                  │ setup.py + .spec     │ pyproject.toml       │
│ Structure               │ flat                 │ src/core/utils       │
│ Build scripts           │ 1 script             │ 3 scripts tách rõ    │
│ Reverse difficulty      │ ⭐⭐⭐               │ ⭐⭐⭐⭐⭐            │
│ Shortcut commands       │ manual               │ Makefile             │
└─────────────────────────┴──────────────────────┴──────────────────────┘
```

Template giữ **đúng triết lý đơn giản** của repo reference: không framework, không CI/CD, không docker — chỉ **src + build scripts + chạy là xong**.