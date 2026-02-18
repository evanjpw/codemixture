.PHONY: bootstrap tangle test check lint clean all verify-selfhost

PYTHON ?= python3
BOOTSTRAP = bootstrap.py

# All .md sources (excluding spec and README)
ALL_SOURCES = tangler.md cli.md checker.md watcher.md

all: bootstrap tangle test

# Phase 1: Bootstrap — use bootstrap.py to tangle core files
bootstrap:
	$(PYTHON) $(BOOTSTRAP) tangler.md
	$(PYTHON) $(BOOTSTRAP) cli.md

# Phase 2: Tangle everything with the real tangler
tangle: bootstrap
	uv run cm tangle $(ALL_SOURCES)

# Verify self-hosting: bootstrap and full tangler produce identical output
verify-selfhost: bootstrap
	@echo "Verifying self-hosting invariant..."
	mkdir -p /tmp/cm-bootstrap /tmp/cm-full
	$(PYTHON) $(BOOTSTRAP) tangler.md --output-dir /tmp/cm-bootstrap
	uv run cm tangle tangler.md --output-dir /tmp/cm-full
	diff -r /tmp/cm-bootstrap /tmp/cm-full
	@echo "Self-hosting verified."
	rm -rf /tmp/cm-bootstrap /tmp/cm-full

test:
	uv run pytest tests/ -v

check:
	uv run cm check $(ALL_SOURCES)

lint:
	uv run ruff check src/ tests/

clean:
	rm -rf src/codemixture/
	rm -rf __pycache__ .pytest_cache .ruff_cache
	find . -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
