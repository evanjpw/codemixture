"""Tests for metadata parsing."""

from codemixture.tangle import extract_metadata, parse_metadata_yaml


def test_parse_yaml_basic():
    """Parse flat key-value pairs."""
    result = parse_metadata_yaml("key: value\nother: thing")
    assert result == {"key": "value", "other": "thing"}


def test_parse_yaml_quoted():
    """Quoted values have quotes stripped."""
    result = parse_metadata_yaml('key: "hello world"')
    assert result == {"key": "hello world"}


def test_parse_yaml_list():
    """Inline lists are parsed into Python lists."""
    result = parse_metadata_yaml("items: [a, b, c]")
    assert result == {"items": ["a", "b", "c"]}


def test_parse_yaml_empty_lines():
    """Empty lines and comments are skipped."""
    result = parse_metadata_yaml("key: value\n\n# comment\nother: thing")
    assert result == {"key": "value", "other": "thing"}


def test_extract_metadata_full(fixture_path):
    """All metadata fields are extracted."""
    source = fixture_path("metadata_full.md").read_text()
    meta = extract_metadata(source)
    assert meta.type == "module"
    assert meta.file == "output.py"
    assert meta.version == "1.2.3"
    assert meta.language == "python"
    assert meta.depends == ["models", "utils"]


def test_extract_metadata_simple(fixture_path):
    """Basic metadata with file and type."""
    source = fixture_path("simple.md").read_text()
    meta = extract_metadata(source)
    assert meta.type == "module"
    assert meta.file == "simple.py"
    assert meta.language == "python"


def test_extract_metadata_none(fixture_path):
    """Document without metadata returns empty DocumentMetadata."""
    source = fixture_path("no_metadata.md").read_text()
    meta = extract_metadata(source)
    assert meta.type is None
    assert meta.file is None
    assert meta.depends == []
