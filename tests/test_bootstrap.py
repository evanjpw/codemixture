"""Tests for bootstrap invariant — bootstrap.py and the full tangler produce identical output."""

import subprocess
import sys
from pathlib import Path

from codemixture.tangle import tangle_file

PROJECT_ROOT = Path(__file__).parent.parent


def test_bootstrap_tangler_invariant(tmp_path):
    """bootstrap.py and the full tangler produce identical tangle.py."""
    tangler_md = PROJECT_ROOT / "tangler.md"

    # Bootstrap output
    bootstrap_dir = tmp_path / "bootstrap"
    bootstrap_dir.mkdir()
    subprocess.run(
        [sys.executable, str(PROJECT_ROOT / "bootstrap.py"), str(tangler_md),
         "--output-dir", str(bootstrap_dir)],
        check=True,
    )

    # Full tangler output
    full_dir = tmp_path / "full"
    full_dir.mkdir()
    tangle_file(tangler_md, output_dir=full_dir)

    # Compare
    bootstrap_file = bootstrap_dir / "src" / "codemixture" / "tangle.py"
    full_file = full_dir / "src" / "codemixture" / "tangle.py"
    assert bootstrap_file.exists(), f"Bootstrap did not produce {bootstrap_file}"
    assert full_file.exists(), f"Full tangler did not produce {full_file}"
    assert bootstrap_file.read_text() == full_file.read_text(), (
        "Bootstrap and full tangler produce different output for tangler.md"
    )


def test_bootstrap_cli_invariant(tmp_path):
    """bootstrap.py and the full tangler produce identical cli.py."""
    cli_md = PROJECT_ROOT / "cli.md"

    # Bootstrap output
    bootstrap_dir = tmp_path / "bootstrap"
    bootstrap_dir.mkdir()
    subprocess.run(
        [sys.executable, str(PROJECT_ROOT / "bootstrap.py"), str(cli_md),
         "--output-dir", str(bootstrap_dir)],
        check=True,
    )

    # Full tangler output
    full_dir = tmp_path / "full"
    full_dir.mkdir()
    tangle_file(cli_md, output_dir=full_dir)

    # Compare cli.py
    for filename in ["src/codemixture/cli.py", "src/codemixture/__init__.py"]:
        bootstrap_file = bootstrap_dir / filename
        full_file = full_dir / filename
        assert bootstrap_file.exists(), f"Bootstrap did not produce {filename}"
        assert full_file.exists(), f"Full tangler did not produce {filename}"
        assert bootstrap_file.read_text() == full_file.read_text(), (
            f"Bootstrap and full tangler produce different output for {filename}"
        )
