"""Tests for code fence extraction."""

from codemixture.tangle import extract_code_blocks


def test_extract_simple(fixture_path):
    """Simple document produces two code blocks."""
    source = fixture_path("simple.md").read_text()
    blocks = extract_code_blocks(source)
    assert len(blocks) == 2
    assert blocks[0].language == "python"
    assert "def hello():" in blocks[0].lines[0]
    assert blocks[1].language == "python"
    assert "def world():" in blocks[1].lines[0]


def test_extract_preserves_order(fixture_path):
    """Code blocks are returned in document order."""
    source = fixture_path("simple.md").read_text()
    blocks = extract_code_blocks(source)
    assert blocks[0].start_line < blocks[1].start_line


def test_extract_output_file(fixture_path):
    """Code blocks get the output file from metadata."""
    source = fixture_path("simple.md").read_text()
    blocks = extract_code_blocks(source)
    for block in blocks:
        assert block.output_file == "simple.py"


def test_extract_tilde_fences(fixture_path):
    """Tilde fences are extracted correctly."""
    source = fixture_path("tilde_fence.md").read_text()
    blocks = extract_code_blocks(source)
    assert len(blocks) == 1
    assert blocks[0].language == "python"
    assert "def tilde():" in blocks[0].lines[0]


def test_extract_multi_file(fixture_path):
    """cm:file directive switches output target."""
    source = fixture_path("multi_file.md").read_text()
    blocks = extract_code_blocks(source)
    assert len(blocks) == 2
    assert blocks[0].output_file == "main.py"
    assert blocks[1].output_file == "helpers.py"


def test_extract_no_metadata(fixture_path):
    """Document without metadata still extracts code blocks."""
    source = fixture_path("no_metadata.md").read_text()
    blocks = extract_code_blocks(source)
    assert len(blocks) == 1
    assert blocks[0].output_file is None


def test_extract_tracks_line_numbers(fixture_path):
    """Code blocks have correct start/end line numbers."""
    source = fixture_path("simple.md").read_text()
    blocks = extract_code_blocks(source)
    assert blocks[0].start_line > 0
    assert blocks[0].end_line > blocks[0].start_line


def test_extract_javascript(fixture_path):
    """JavaScript code blocks are extracted with correct language."""
    source = fixture_path("javascript.md").read_text()
    blocks = extract_code_blocks(source)
    assert len(blocks) == 2
    for block in blocks:
        assert block.language == "javascript"
