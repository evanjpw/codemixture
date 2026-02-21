# Codemixture

[![PyPI](https://img.shields.io/pypi/v/codemixture)](https://pypi.org/project/codemixture/)
[![Python](https://img.shields.io/pypi/pyversions/codemixture)](https://pypi.org/project/codemixture/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Tests](https://img.shields.io/github/actions/workflow/status/evanjpw/codemixture/test.yml?label=tests)](https://github.com/evanjpw/codemixture/actions)

Literate programming for humans and AI, working together.

In 1984, Donald Knuth introduced [literate programming](https://en.wikipedia.org/wiki/Literate_programming) — the idea
that programs should be written as literature, with prose explaining the design and code implementing it, woven together
in a single document. The idea was right. The tooling never caught on.

Codemixture picks up where Knuth left off, redesigned for how software is actually built today: **by humans and AI
agents collaborating on the same codebase.** When an AI agent opens a codemixture document, it gets the design
rationale, constraints, and intent surrounding every piece of code — not scattered across stale READMEs, commit
messages, and Slack threads, but right there, interwoven with the implementation. When a human reads the same document,
they get a program that explains itself.

## Why Now

AI coding agents are transforming software development, but they work from context that's fragmented and lossy. The
*why* behind code lives in documents that drift from the implementation. The *what* lives in code that's stripped of
intent. Agents guess at both.

Codemixture solves this by making the documentation and the code the same artifact:

- **The prose is context for the AI.** Design rationale, constraints, and intent are always current because they live next to the code they describe.
- **The code is the implementation.** Standard fenced code blocks, valid in their target language, extracted by tangling.
- **The document is the source of truth.** Not the generated code, not a separate spec — the markdown file itself.

Unlike Knuth's WEB system, codemixture documents are **valid CommonMark** — they render on GitHub, in VS Code, in any
markdown viewer with zero preprocessing. And unlike WEB, the macros are **valid comments** in the target language, so
code blocks pass linters and language servers unchanged.

## What It Looks Like

A complete codemixture document:

````markdown
# Hello World

<!-- codemixture
type: module
file: hello.py
language: python
-->

A simple greeting program.

```python
def main():
    print("Hello from codemixture!")

if __name__ == "__main__":
    main()
```
````

Run `cm tangle hello.md` and out comes `hello.py`.

For more complex programs, named sections let you define code in the order that makes sense for explanation, then
assemble it in the order the language requires:

````markdown
```python
# @begin(imports)
import sys
# @end(imports)
```

Later, we can include that section:

```python
# @include(imports)

def main():
    print("hello")
```
````

## Install

```bash
pip install codemixture
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv tool install codemixture
```

For file watching support:

```bash
pip install codemixture[watch]
```

## Quick Start

```bash
# Create a new project
cm init myproject --language python

# Write your program as markdown, then tangle it
cm tangle myproject.md

# Validate documents
cm check myproject.md

# Watch for changes and re-tangle automatically
cm watch myproject.md
```

### From Source

```bash
git clone https://github.com/evanjpw/codemixture && cd codemixture
python3 bootstrap.py tangler.md && python3 bootstrap.py cli.md
uv sync --all-extras
uv run cm tangle tangler.md cli.md checker.md watcher.md
uv run pytest tests/ -v
```

## How It Works

**Tangling** extracts executable code from `.md` files:

```bash
cm tangle mymodule.md              # Single file
cm tangle *.md                     # Project (enables cross-document refs)
cm tangle mymodule.md --dry-run    # Preview without writing
```

**Checking** validates documents without tangling:

```bash
cm check *.md           # Report errors and warnings
cm check *.md --strict  # Treat warnings as errors
```

**Watching** re-tangles on file changes:

```bash
cm watch *.md           # Requires: pip install codemixture[watch]
```

**Initializing** scaffolds a new project:

```bash
cm init myproject --language python
```

## The Workflow

Codemixture isn't just a file format — it's a way of working. We developed this workflow by building projects with it
(see `examples/retro_robots/`). We are working on a process for collecting insights from these projects & feeding them
back to the codemixture tools/documents/prompts/procedures. We will eventually share this meta-process to allow collaborators to use it.

### Prose first, code second

Write the prose section before writing the code block. The prose is the spec — it captures design intent, constraints,
and rationale. Review the prose before implementing it. This is the highest-leverage review point: if the prose is wrong,
every line of code that follows will be wrong.

### The review cycle

Three natural checkpoints in a human-AI collaboration:

1. **After prose, before code.** The human reviews the AI's prose draft. This is where design conflicts surface — the
   human might say "also add arrow key support" or "use ABC instead of Protocol." Cheaper to catch here than after
   implementation.
2. **After architectural changes.** Abstraction boundaries, protocol designs, and module splits have lasting
   consequences. Pause for alignment.
3. **After tests.** Tests encode what "correct" means. Both collaborators should agree on that definition.

### Testing strategy

Scenario tests verify that specific cases work. Invariant tests verify that nothing is fundamentally broken. Both are
needed. When code has multiple interacting branches, test pairwise combinations — not just each branch in isolation.
Fuzz tests that check invariants across thousands of random inputs catch interaction bugs that targeted scenarios miss.

Tests belong in codemixture documents too. A `*_tests.md` document tangles to test files and includes prose explaining
what's verified and why. This keeps tests from being ephemeral.

### The document is the anti-DRY mechanism

A common problem with AI-generated code is accumulation of superseded implementations. Codemixture's narrative structure
resists this: if a function isn't part of the story, it doesn't belong. Dead code is conspicuous in a document that
reads as prose. The narrative is a structural constraint that keeps the codebase clean.

### Bidirectional review

The AI should review the human's edits, not just implement requests. The human should review the AI's prose, not just
approve code. The collaboration is mutual.

## Self-Hosting

Codemixture is written in codemixture. The `.md` files in this repository are the source of truth:

| Document | Produces | Description |
|----------|----------|-------------|
| `tangler.md` | `tangle.py` | The tangler — code extraction and macro resolution |
| `cli.md` | `cli.py`, `__init__.py` | The `cm` command-line tool |
| `checker.md` | `check.py` | Document validator |
| `watcher.md` | `watch.py` | File watcher with debouncing |

`bootstrap.py` is the only non-`.md` Python source — a minimal ~90-line tangler that bootstraps the real one.

## Format Specification

See `codemixture.md` for the complete format specification, including:

- Document anatomy (prose, code, metadata)
- The macro system (`@begin`/`@end`, `@include`, `@append`)
- Cross-document references
- Multiple output files
- Metadata fields

## Acknowledgments

Codemixture builds on Donald Knuth's literate programming, which introduced the fundamental insight that programs
should be written for humans to read. The concepts of tangling (extracting code) and weaving (producing documentation)
originate in his [WEB](https://en.wikipedia.org/wiki/WEB) system (1984). Subsequent tools —
[noweb](https://www.cs.tufts.edu/~nr/noweb/), [org-babel](https://orgmode.org/worg/org-contrib/babel/),
[Literate](https://zyedidia.github.io/literate/) — explored variations on the theme. Codemixture is a new take, shaped
by the emergence of AI coding agents as first-class participants in the development process.

## License

MIT
