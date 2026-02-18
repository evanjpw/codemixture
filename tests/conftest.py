"""Shared test fixtures for codemixture tests."""

from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_dir():
    return FIXTURES_DIR


@pytest.fixture
def fixture_path():
    """Return a function that resolves fixture paths."""
    def _fixture_path(name: str) -> Path:
        return FIXTURES_DIR / name
    return _fixture_path
