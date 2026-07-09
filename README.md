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
