"""Tests for the document checker."""

from codemixture.check import check_file


def test_check_valid_simple(fixture_path):
    """Valid simple document passes checks."""
    diagnostics = check_file(fixture_path("simple.md"))
    errors = [d for d in diagnostics if d.severity == "error"]
    assert len(errors) == 0


def test_check_valid_sections(fixture_path):
    """Valid document with sections passes checks."""
    diagnostics = check_file(fixture_path("sections.md"))
    errors = [d for d in diagnostics if d.severity == "error"]
    assert len(errors) == 0


def test_check_no_metadata_warning(fixture_path):
    """Document without file metadata gets a warning."""
    diagnostics = check_file(fixture_path("no_metadata.md"))
    warnings = [d for d in diagnostics if d.severity == "warning"]
    assert any("file" in d.message for d in warnings)


def test_check_duplicate_error(fixture_path):
    """Duplicate section is reported as error."""
    diagnostics = check_file(fixture_path("error_duplicate.md"))
    errors = [d for d in diagnostics if d.severity == "error"]
    assert len(errors) > 0


def test_check_unresolved_error(fixture_path):
    """Unresolved include is reported as error."""
    diagnostics = check_file(fixture_path("error_unresolved.md"))
    errors = [d for d in diagnostics if d.severity == "error"]
    assert len(errors) > 0
