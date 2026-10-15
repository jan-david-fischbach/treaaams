# Makefile — convenience targets for the derivative package workflow
# Assumes `uv` is installed.  Replace `uv run python` with `python` if needed.

.PHONY: help fetch install build clean patch-dry-run test test-upstream

PYTHON   := uv run python
VERSION  := 0.4.6c5   # upstream treams version to pin

help:
	@echo "Targets:"
	@echo "  make fetch       Fetch upstream, apply patches"
	@echo "  make editable    Fetch upstream, apply patches, install -e (dev mode)"
	@echo "  make clean       Remove _build/ and *.so / *.pyd artefacts"
	@echo "  make test        Run the test suite"
	@echo "  make test-upstream  Run the upstream treams unit tests against treaaams"
	@echo "  make patch-dry-run  Check that all patches apply cleanly (no install)"

fetch:
	$(PYTHON) scripts/fetch_and_patch.py --version $(VERSION)

install:
	$(PYTHON) scripts/fetch_and_patch.py --version $(VERSION) --install

build:
	$(PYTHON) scripts/fetch_and_patch.py --version $(VERSION) --build

TEST_PYTHON := uv run --no-sync --with pytest-regressions --with h5py python

# Tests of this package (needs `make install` first)
test:
	$(TEST_PYTHON) -m pytest tests

# Upstream treams unit tests against treaaams; intended differences are xfail
test-upstream:
	PYTHONPATH=tests $(TEST_PYTHON) -m pytest _build/treams_src/tests/unit \
	    --rootdir _build/treams_src -c _build/treams_src/pyproject.toml -p upstream_xfail

patch-dry-run:
	@echo "Checking patches against _build/treams_src …"
	@for p in patches/*.patch; do \
	    echo "  $$p"; \
	    patch -p1 --dry-run --directory _build/treams_src < $$p || exit 1; \
	done
	@echo "All patches apply cleanly."

clean:
	rm -rf _build/
	find src -name "*.so" -o -name "*.pyd" -o -name "*.c" | xargs rm -f
	rm -rf src/treaaams.egg-info
