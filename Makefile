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
	@grep -E '^[a-zA-Z_-]+:.*?##' $(MAKEFILE_LIST) | sort | 		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-22s\033[0m %s\n", $$1, $$2}'
