"""Integration tests for the full tangle pipeline."""

from codemixture.tangle import tangle_file


def test_tangle_simple(fixture_path, tmp_path):
    """Simple concatenation produces correct output."""
    results = tangle_file(fixture_path("simple.md"), output_dir=tmp_path)
    assert "simple.py" in results
    content = results["simple.py"]
    assert "def hello():" in content
    assert "def world():" in content
    # hello should come before world (document order)
    assert content.index("hello") < content.index("world")


def test_tangle_sections(fixture_path, tmp_path):
    """Section resolution produces correct output."""
    results = tangle_file(fixture_path("sections.md"), output_dir=tmp_path)
    assert "sections.py" in results
    content = results["sections.py"]
    assert "import os" in content
    assert "import sys" in content
    assert "def main():" in content


def test_tangle_indentation(fixture_path, tmp_path):
    """Include indentation is applied correctly."""
    results = tangle_file(fixture_path("indentation.md"), output_dir=tmp_path)
    assert "indentation.py" in results
    content = results["indentation.py"]
    lines = content.splitlines()
    # The body should be indented inside outer()
    body_start = next(i for i, line in enumerate(lines) if "print(\"inside\")" in line)
    assert lines[body_start].startswith("    ")


def test_tangle_append(fixture_path, tmp_path):
    """@append sections are concatenated."""
    results = tangle_file(fixture_path("append.md"), output_dir=tmp_path)
    assert "append.py" in results
    content = results["append.py"]
    assert "import os" in content
    assert "import sys" in content
    assert "import json" in content


def test_tangle_multi_file(fixture_path, tmp_path):
    """Multiple output files are produced."""
    results = tangle_file(fixture_path("multi_file.md"), output_dir=tmp_path)
    assert "main.py" in results
    assert "helpers.py" in results
    assert "def main():" in results["main.py"]
    assert "def helper():" in results["helpers.py"]


def test_tangle_writes_files(fixture_path, tmp_path):
    """Tangle actually writes files to disk."""
    tangle_file(fixture_path("simple.md"), output_dir=tmp_path)
    assert (tmp_path / "simple.py").exists()
    content = (tmp_path / "simple.py").read_text()
    assert "def hello():" in content


def test_tangle_dry_run(fixture_path, tmp_path):
    """Dry run does not write files."""
    results = tangle_file(fixture_path("simple.md"), output_dir=tmp_path, dry_run=True)
    assert len(results) > 0
    assert not (tmp_path / "simple.py").exists()


def test_tangle_javascript(fixture_path, tmp_path):
    """JavaScript document tangles correctly with // comments."""
    results = tangle_file(fixture_path("javascript.md"), output_dir=tmp_path)
    assert "output.js" in results
    content = results["output.js"]
    assert "function greet" in content
    assert "console.log" in content


def test_tangle_tilde_fence(fixture_path, tmp_path):
    """Tilde-fenced blocks are tangled correctly."""
    results = tangle_file(fixture_path("tilde_fence.md"), output_dir=tmp_path)
    assert "tilde.py" in results
    assert "def tilde():" in results["tilde.py"]


def test_tangle_strips_directives(fixture_path, tmp_path):
    """@begin/@end/@append lines are stripped from output."""
    results = tangle_file(fixture_path("sections.md"), output_dir=tmp_path)
    content = results["sections.py"]
    assert "@begin" not in content
    assert "@end" not in content
