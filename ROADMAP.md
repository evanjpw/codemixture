# Codemixture Roadmap

## 0.1.0 (current)

Reference implementation of the codemixture format:
- Tangler with full macro system (@begin/@end, @include, @append)
- Cross-document references
- CLI: tangle, check, watch, init
- Self-hosting (codemixture is written in codemixture)
- Zero runtime dependencies

## Next

### Project templates (`cm init --template`)

Scaffolding templates for common project types. Reduces friction for both humans (good starting structure to edit) and LLMs (clear conventions to follow).

Candidates:
- `python-cli` — CLI tool with argparse
- `python-lib` — library with public API
- `rust-cargo` — Rust project with Cargo.toml generation
- `typescript-node` — Node.js project
- `multi-language` — polyglot project

Open questions:
- Are templates `.md` files that get copied, or structured data that `cm init` interprets?
- Should templates include a `CLAUDE.md` / LLM guide? Probably yes.
- How do templates handle project-specific values (name, version)? Simple string substitution? Codemixture's own macro system?

### Linting support (`cm lint`)

Run language-appropriate linters on code extracted from `.md` files, mapping errors back to source line numbers. This is important because standard linting tools can't process markdown-embedded code.

### Config file generation

Generate `pyproject.toml`, `Cargo.toml`, `package.json`, etc. from codemixture project metadata. The spec describes this but the current implementation doesn't do it yet.

### Weaving

Optional enhanced documentation output — cross-reference links, table of contents, navigation aids. Low priority since the markdown already renders well.

### Editor integration

- VS Code extension: syntax highlighting for directives, go-to-definition for @include
- Language server: autocomplete section names, show section contents on hover

### CI support

- GitHub Action for `cm tangle && cm check`
- Pre-commit hook

### Workflow documentation

The retro_robots example project produced a detailed process log documenting the
human-AI collaboration workflow (see `nah/retro_robots_log.md`). Key findings are
now in the README's "The Workflow" section. Future work:
- Expand into a standalone workflow guide or tutorial
- Build more example projects to test whether the workflow generalizes across
  domains (games, CLIs, libraries, web services)

## Design Decisions to Make

### Source file layout convention

Currently the `.md` source files sit in the project root. Should we recommend a convention for larger projects? Options:
- Root (current) — simplest, good for small projects
- Dedicated directory (`cm/`, `doc/`, `literate/`) — better for large projects
- Match the output structure — `.md` files mirror `src/` layout

### Test document convention

**Answered (from retro_robots experiment):** User projects should put tests in
codemixture documents. Convention: `<name>_tests.md` tangles to `tests/test_<name>.py`.
The test document includes prose explaining what's verified and why — this prevents
tests from being ephemeral and undocumented. The tangler's own tests remain plain
`.py` files to avoid circular dependency.

Invariant/fuzz tests should be standard practice for any stateful system. The
retro_robots fuzz test (5,000 random games, 4 invariants checked every turn) found
a collision bug that 23 scenario tests missed.

### LLM guide convention

`CLAUDE.md` is Claude-specific. The codemixture format itself is LLM-agnostic. Should we:
- Keep `CLAUDE.md` as the convention (it's becoming a de facto standard)
- Define a generic `.llmrc` or `AI.md` convention
- Let each project choose

### Formatting and linting of source documents

Standard formatters and linters don't understand code inside markdown. Options:
- `cm lint` extracts code, runs linter, maps errors back (planned above)
- `cm fmt` reformats code blocks in-place
- Editor plugins that understand the format
- Accept that this is a long-term problem and document workarounds
