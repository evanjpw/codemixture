# Codemixture — AI Agent Guide

## What is this?

Codemixture is a literate programming system. The `.md` files are the source of truth — they contain both prose and code. The `src/codemixture/` directory is **generated** by tangling and should never be edited directly.

## Key files

- `codemixture.md` — The format specification
- `bootstrap.py` — Minimal tangler (~80 lines), the ONLY non-.md Python source
- `tangler.md` — The real tangler implementation (tangles to `src/codemixture/tangle.py`)
- `cli.md` — CLI implementation (tangles to `src/codemixture/cli.py` + `__init__.py`)
- `checker.md` — Document validator (tangles to `src/codemixture/check.py`)
- `watcher.md` — File watcher (tangles to `src/codemixture/watch.py`)

## Bootstrap constraint

`tangler.md` and `cli.md` must use **simple concatenation** style — no `@begin`/`@end`/`@include` macros in their code blocks. Code blocks concatenated in document order must produce valid Python. This is because `bootstrap.py` can only do dumb concatenation.

Other documents (`checker.md`, `watcher.md`, examples) can use the full macro system.

## Workflow

```bash
# Bootstrap: tangle core files with the minimal tangler
python bootstrap.py tangler.md
python bootstrap.py cli.md

# Now the real tangler is available
cm tangle *.md          # Tangle everything
cm check *.md           # Validate documents
pytest tests/ -v        # Run tests

# Or use Make
make bootstrap          # Bootstrap only
make all                # Bootstrap + tangle + test
```

## Rules

1. **Never edit files in `src/codemixture/` directly** — edit the `.md` files and re-tangle
2. **Never add `@begin`/`@end`/`@include` to `tangler.md` or `cli.md`** — they must be bootstrap-compatible
3. **Tests are regular `.py` files** (not codemixture documents) to avoid circular dependency
4. **Zero external runtime dependencies** — only stdlib for core functionality
