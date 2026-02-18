#!/usr/bin/env python3
"""Minimal bootstrap tangler for codemixture.

This is the ONLY non-.md Python source file in the project. It performs dumb
fence extraction — no macro processing, just concatenation of code blocks in
document order. It is used to bootstrap the real tangler from tangler.md.

Usage:
    python bootstrap.py tangler.md [--output-dir DIR]
    python bootstrap.py cli.md [--output-dir DIR]
"""

import re
import sys
from pathlib import Path

FENCE_OPEN = re.compile(r"^(`{3,}|~{3,})\s*(\w+)?\s*$")
METADATA_BLOCK = re.compile(
    r"<!--\s*codemixture\s*\n(.*?)-->", re.DOTALL
)
INLINE_FILE = re.compile(r"<!--\s*cm:file\s+(\S+)\s*-->")


def parse_metadata(text: str) -> dict[str, str]:
    """Extract key-value pairs from a YAML-like metadata block."""
    meta = {}
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            value = value.strip().strip('"').strip("'")
            if value.startswith("[") and value.endswith("]"):
                value = [v.strip() for v in value[1:-1].split(",")]
            meta[key.strip()] = value
    return meta


def extract(source: str) -> dict[str, list[str]]:
    """Extract code blocks from a codemixture document, grouped by output file.

    Returns a dict mapping file paths to lists of code lines.
    """
    # Parse document-level metadata for default output file
    meta_match = METADATA_BLOCK.search(source)
    default_file = None
    if meta_match:
        meta = parse_metadata(meta_match.group(1))
        default_file = meta.get("file")

    current_file = default_file
    files: dict[str, list[str]] = {}
    lines = source.splitlines()
    i = 0

    while i < len(lines):
        # Check for inline cm:file directive
        inline_match = INLINE_FILE.match(lines[i])
        if inline_match:
            current_file = inline_match.group(1)
            i += 1
            continue

        # Check for fence opening
        fence_match = FENCE_OPEN.match(lines[i])
        if fence_match and current_file:
            fence_marker = fence_match.group(1)[0]
            fence_len = len(fence_match.group(1))
            i += 1
            block_lines = []
            while i < len(lines):
                close = re.match(
                    rf"^{re.escape(fence_marker)}{{{fence_len},}}\s*$",
                    lines[i],
                )
                if close:
                    break
                block_lines.append(lines[i])
                i += 1
            if current_file not in files:
                files[current_file] = []
            files[current_file].extend(block_lines)

        i += 1

    return files


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python bootstrap.py FILE.md [--output-dir DIR]", file=sys.stderr)
        return 1

    md_path = Path(sys.argv[1])
    output_dir = Path(".")
    if "--output-dir" in sys.argv:
        idx = sys.argv.index("--output-dir")
        output_dir = Path(sys.argv[idx + 1])

    source = md_path.read_text(encoding="utf-8")
    files = extract(source)

    if not files:
        print(f"bootstrap: no output files found in {md_path}", file=sys.stderr)
        return 1

    for filepath, code_lines in files.items():
        out = output_dir / filepath
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(code_lines) + "\n", encoding="utf-8")
        print(f"  {out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
