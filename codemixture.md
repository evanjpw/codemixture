# Codemixture

<!-- codemixture
type: specification
version: 0.1.0
-->

Codemixture is a literate programming system for the AI coding era. Programs are
written as markdown documents with executable code in standard fenced code blocks.
The prose — design rationale, specifications, constraints, prompts — is interwoven
with the code. The documents are simultaneously human-readable documentation,
AI-readable context, and executable programs.

## Principles

**Valid markdown.** Every codemixture document is valid CommonMark. It renders
correctly on GitHub, in VS Code, in any markdown viewer. No custom file extensions,
no preprocessing required to read it.

**Valid code.** Every fenced code block contains valid code in its target language.
No special syntax that breaks parsers, linters, or language servers. Macros are
expressed as comments in the target language.

**Invisible metadata.** Document metadata lives in HTML comments (`<!-- -->`),
which are valid markdown and render as nothing. The toolchain information is present
but invisible to readers.

**Minimal new concepts.** Heading structure provides organization. Comment
directives provide cross-references. HTML comments provide metadata. Everything
else is just markdown and code.

## Document Anatomy

A codemixture document has three layers, all valid CommonMark:

### Layer 1: Prose

Headings, paragraphs, lists — standard markdown. This layer is simultaneously:

- Design documentation for human readers
- Context and intent for AI coding agents
- Specification that the code implements

The heading hierarchy provides organizational structure. How headings map to
program structure is a convention, not enforced by the toolchain — a project
can define its own mapping.

### Layer 2: Code

Standard fenced code blocks with language identifiers. This is the program.

Code blocks are extracted in document order during tangling. Each block must be
valid, parseable code in the declared language (including the comment directives,
which are just comments).

### Layer 3: Metadata

HTML comments carry information for the codemixture toolchain. They are invisible
when the document is rendered.

Document-level metadata appears near the top of the file:

<!-- codemixture
file: src/codemixture/tangle.py
depends: [models]
-->

The metadata format is YAML inside an HTML comment that begins with the word
`codemixture`.

Inline metadata can annotate specific code blocks or sections:

<!-- cm:file src/helpers.py -->

Single-line metadata uses the `cm:` prefix.

#### Metadata Fields

- `type` — document type: `module`, `specification`, `project`, `test`
- `file` — output file path this document tangles to
- `depends` — list of other codemixture documents this one references
- `version` — version string
- `language` — default language for code fences that don't specify one

## The Macro System

Codemixture macros are **comment directives** — instructions to the tangler
written as comments in the target language. Because they are comments, they are
syntactically valid code. Because they follow a recognizable pattern (`@keyword`),
the tangler can find and process them.

The comment syntax varies by language but the directive syntax is uniform:

| Language          | Directive example            |
|-------------------|------------------------------|
| Python, Shell, Ruby | `# @include(name)`        |
| JS, TS, Rust, Go, C, Java | `// @include(name)` |
| SQL               | `-- @include(name)`          |
| CSS               | `/* @include(name) */`       |
| HTML              | `<!-- @include(name) -->`    |

The tangler infers comment syntax from the language identifier on the code fence.

### @begin / @end — Named Sections

A named section is a span of code that can be referenced from elsewhere. The
`@begin` and `@end` directives mark its boundaries:

```python
# @begin(imports)
import sys
from pathlib import Path
# @end(imports)
```

A named section can appear inside a larger code block alongside other code. The
name is the identifier in parentheses. Names are scoped to the document unless
qualified with a document reference.

### @include — Reference a Section

The `@include` directive is replaced during tangling with the contents of the
named section it references:

```python
# @include(imports)

def main():
    # @include(argument_parsing)
    # @include(process_files)
    return 0
```

**Indentation is preserved.** The included code is indented to match the
indentation of the `@include` directive. This matters in indentation-sensitive
languages like Python, but is correct behavior everywhere — the included code
appears at the structural level where it was requested.

### @append — Extend a Section

Adds to an existing named section. This allows building up a section
incrementally across the document, defining it piece by piece as the
explanation progresses:

```python
# @append(imports)
import json
import tomllib
# @end(imports)
```

Multiple `@append` blocks for the same name are concatenated in document order.

### Cross-Document References

To include a section defined in another codemixture document:

```python
# @include(models:user_class)
```

The syntax is `document:section`, where `document` is the stem of another `.md`
file (i.e., `models` refers to `models.md`). The tangler resolves these by
searching the project's codemixture documents.

An unqualified `@include(name)` searches the current document first, then
falls back to project-wide search.

## Tangling

Tangling extracts executable code from a codemixture document. The process:

1. Parse the markdown and extract all fenced code blocks in document order.
2. Identify named sections (`@begin`/`@end`) and collect them by name.
3. For each `@include` directive, substitute the named section's contents,
   applying indentation.
4. Resolve `@append` directives by concatenating to their target sections.
5. Resolve cross-document references by loading and tangling the referenced
   document.
6. Write the assembled code to the output path specified in document metadata.

If no `@include` or `@begin`/`@end` directives are present, tangling simply
concatenates all code fences of the document's primary language in order. This
is the simple case — a straightforward document with code blocks that read
top-to-bottom.

### Multiple Output Files

A single document can produce multiple output files using inline metadata:

<!-- cm:file src/main.py -->

```python
def main():
    print("hello")
```

<!-- cm:file src/helpers.py -->

```python
def helper():
    pass
```

Each `cm:file` annotation applies to the code blocks that follow it, until the
next `cm:file` or end of document.

## Weaving

In traditional literate programming, weaving produces formatted documentation
from the source. In codemixture, **the source is already the documentation.**
The markdown renders directly in any viewer.

Weaving is therefore optional and lightweight — it might add cross-reference
links, a table of contents, or navigation aids, but the document is fully
readable without it.

## Project Structure

A codemixture project is a directory of `.md` files. One file is the **project
root** — it carries project-level metadata (name, version, dependencies,
build configuration) and serves as the entry point.

<!-- codemixture
type: project
name: myproject
version: 0.1.0
python_requires: ">=3.11"
-->

The project root document replaces `pyproject.toml`, `package.json`, or
`Cargo.toml` — or more precisely, the tangler can generate those files from the
project metadata. The human writes and reads markdown; the toolchain produces
whatever config files the underlying language ecosystem requires.

### Conventional Layout

A minimal project:

```
myproject/
  myproject.md          # project root — metadata, overview, entry point
  models.md             # a module
  auth.md               # another module
```

Tangling produces:

```
myproject/
  myproject.md
  models.md
  auth.md
  src/                  # generated
    myproject/
      __init__.py
      models.py
      auth.py
  pyproject.toml        # generated from project metadata
```

The generated files are artifacts. The `.md` files are the source of truth.

## AI Workflow

The codemixture format is designed around how AI coding agents actually work:

**Context is built in.** When an agent opens a codemixture document, it gets the
design rationale, constraints, and intent surrounding every piece of code. No
separate context files, no stale documentation, no need to grep through commit
messages to understand *why*.

**Prompts are part of the program.** The prose in a codemixture document can
include explicit instructions for the AI: "This function must handle the case
where the database connection is lost" or "Keep this module under 200 lines."
These are simultaneously documentation for humans and directives for agents.

**The edit loop is natural.** When an agent modifies code, the surrounding prose
provides guardrails. When a human updates the spec prose, the agent has clear
instructions for what the code should do next. The prose and code co-evolve in
the same artifact.

**Specs before code.** A developer can write a section as pure prose — a
specification — and then ask an AI agent to fill in the code blocks. The document
structure is the scaffolding; the code fills it in.
