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

## CI and `uv run` gotchas

**Bootstrap requires `--no-project`.** During bootstrap, `src/codemixture/__init__.py` doesn't exist yet. Running `uv run python bootstrap.py` (without `--no-project`) triggers a package build that fails because the source files haven't been created. Use `uv run --no-project python bootstrap.py` for bootstrap steps.

**Always specify `--python` with `uv run` in CI.** If you omit `--python`, `uv run` may pick up the system Python (a different version than the one installed for the matrix), which destroys the `.venv` and loses dev dependencies (ruff, pytest). Every `uv run` step in CI should include `--python ${{ matrix.python-version }}`.

**Local CI testing with `act`.** Run `act --container-architecture linux/amd64` to test GitHub Actions locally. Note: `act` sometimes reports "Job failed" due to `setup-uv@v5` post-action cleanup issues — check the individual step results, not just the final status.

## Rules

1. **Never edit files in `src/codemixture/` directly** — edit the `.md` files and re-tangle
2. **Never add `@begin`/`@end`/`@include` to `tangler.md` or `cli.md`** — they must be bootstrap-compatible
3. **Tests for the tangler itself are regular `.py` files** (not codemixture documents) to avoid circular dependency. User projects should put tests in codemixture documents (`*_tests.md`).
4. **Zero external runtime dependencies** — only stdlib for core functionality

## Process for AI agents

When working on a codemixture project, follow this workflow:

### Write prose before code

Draft the prose section first and present it for human review. The prose is the spec — it captures design intent. Do not write the code block until the prose is approved. This prevents wasted implementation effort on the wrong design.

### Pause at decision points

Some decisions belong to the human. Before making them unilaterally, present options:
- Abstraction choices (Protocol vs ABC, class vs function)
- Audience-facing decisions (key bindings, naming conventions, API design)
- Architectural boundaries (what to separate, what to merge)
- Anything that constrains future work

Tactical decisions (data structures, variable names, algorithm details) can be made freely.

### Test with invariants, not just scenarios

When testing stateful logic, write both:
- **Scenario tests** for specific cases with known expected outcomes
- **Invariant tests** that check properties across many random inputs

When code has multiple interacting branches, test pairwise combinations. A common failure mode: testing each branch in isolation while missing interactions between them.

### Review the human's edits

When the human modifies the document, read the changes and flag misalignments with the codebase or stated design. The collaboration is bidirectional.

### Keep the narrative clean

If a function isn't described in the prose, it doesn't belong in the code. If prose describes something that no longer exists, update or remove it. The document should read coherently — dead code and orphaned prose are both defects.
