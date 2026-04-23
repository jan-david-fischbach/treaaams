# Makefile — convenience targets for the derivative package workflow
# Assumes `uv` is installed.  Replace `uv run python` with `python` if needed.

.PHONY: help fetch build editable clean patch-dry-run test

PYTHON   := uv run python
VERSION  := 0.4.6   # upstream treams version to pin

help:
	@echo "Targets:"
	@echo "  make build       Fetch upstream, apply patches, install (compiled)"
	@echo "  make editable    Fetch upstream, apply patches, install -e (dev mode)"
	@echo "  make clean       Remove _build/ and *.so / *.pyd artefacts"
	@echo "  make test        Run the test suite"
	@echo "  make patch-dry-run  Check that all patches apply cleanly (no install)"

build:
	$(PYTHON) scripts/build_patched.py --version $(VERSION)

editable:
	$(PYTHON) scripts/build_patched.py --version $(VERSION) --editable

# Re-apply patches to an already-fetched tree and reinstall (fast iteration).
rebuild:
	$(PYTHON) scripts/build_patched.py --no-fetch --editable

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
	rm -rf src/creams.egg-info
