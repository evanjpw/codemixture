"""Tests for the CLI."""

from codemixture.cli import main


def test_cli_tangle(fixture_path, tmp_path):
    """cm tangle produces output files."""
    fixture = fixture_path("simple.md")
    exit_code = main(["tangle", str(fixture), "--output-dir", str(tmp_path)])
    assert exit_code == 0
    assert (tmp_path / "simple.py").exists()


def test_cli_tangle_dry_run(fixture_path, tmp_path):
    """cm tangle --dry-run does not write files."""
    fixture = fixture_path("simple.md")
    exit_code = main(["tangle", str(fixture), "--output-dir", str(tmp_path), "--dry-run"])
    assert exit_code == 0
    assert not (tmp_path / "simple.py").exists()


def test_cli_tangle_missing_file(tmp_path):
    """cm tangle with nonexistent file returns error."""
    exit_code = main(["tangle", str(tmp_path / "nonexistent.md")])
    assert exit_code == 1


def test_cli_check(fixture_path):
    """cm check on valid file returns 0."""
    fixture = fixture_path("simple.md")
    exit_code = main(["check", str(fixture)])
    assert exit_code == 0


def test_cli_check_error(fixture_path):
    """cm check on invalid file returns 1."""
    fixture = fixture_path("error_duplicate.md")
    exit_code = main(["check", str(fixture)])
    assert exit_code == 1


def test_cli_init(tmp_path):
    """cm init creates a project file."""
    project_dir = tmp_path / "myproject"
    exit_code = main(["init", str(project_dir), "--name", "myproject"])
    assert exit_code == 0
    project_file = project_dir / "myproject.md"
    assert project_file.exists()
    content = project_file.read_text()
    assert "myproject" in content
    assert "codemixture" in content


def test_cli_no_command(capsys):
    """cm with no command prints help and returns 0."""
    exit_code = main([])
    assert exit_code == 0


def test_cli_tangle_multiple(fixture_path, tmp_path):
    """cm tangle with multiple files processes as project."""
    f1 = fixture_path("simple.md")
    f2 = fixture_path("multi_file.md")
    exit_code = main(["tangle", str(f1), str(f2), "--output-dir", str(tmp_path)])
    assert exit_code == 0
    assert (tmp_path / "simple.py").exists()
    assert (tmp_path / "main.py").exists()
    assert (tmp_path / "helpers.py").exists()
