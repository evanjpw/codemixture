"""Tests for @include resolution and indentation preservation."""

import pytest

from codemixture.tangle import (
    CircularIncludeError,
    NamedSection,
    UnresolvedIncludeError,
    resolve_includes,
)


def test_basic_include():
    """@include substitutes section contents."""
    sections = {
        "greeting": NamedSection(name="greeting", lines=["print('hello')"]),
    }
    lines = ["# @include(greeting)"]
    result = resolve_includes(lines, sections, "python")
    assert result == ["print('hello')"]


def test_include_preserves_indentation():
    """Indentation of @include line is prepended to included lines."""
    sections = {
        "body": NamedSection(name="body", lines=["print('a')", "print('b')"]),
    }
    lines = ["    # @include(body)"]
    result = resolve_includes(lines, sections, "python")
    assert result == ["    print('a')", "    print('b')"]


def test_include_preserves_empty_lines():
    """Empty lines in included sections are not indented."""
    sections = {
        "body": NamedSection(name="body", lines=["x = 1", "", "y = 2"]),
    }
    lines = ["    # @include(body)"]
    result = resolve_includes(lines, sections, "python")
    assert result == ["    x = 1", "", "    y = 2"]


def test_nested_include():
    """Includes within includes are resolved recursively."""
    sections = {
        "inner": NamedSection(name="inner", lines=["x = 1"]),
        "outer": NamedSection(name="outer", lines=["# @include(inner)", "y = 2"]),
    }
    lines = ["# @include(outer)"]
    result = resolve_includes(lines, sections, "python")
    assert result == ["x = 1", "y = 2"]


def test_unresolved_include():
    """Referencing a nonexistent section raises UnresolvedIncludeError."""
    lines = ["# @include(nonexistent)"]
    with pytest.raises(UnresolvedIncludeError):
        resolve_includes(lines, {}, "python")


def test_circular_include():
    """Circular references raise CircularIncludeError."""
    sections = {
        "a": NamedSection(name="a", lines=["# @include(b)"]),
        "b": NamedSection(name="b", lines=["# @include(a)"]),
    }
    lines = ["# @include(a)"]
    with pytest.raises(CircularIncludeError):
        resolve_includes(lines, sections, "python")


def test_non_include_directives_pass_through():
    """Non-include lines pass through unchanged."""
    sections = {
        "x": NamedSection(name="x", lines=["a = 1"]),
    }
    lines = ["before", "# @include(x)", "after"]
    result = resolve_includes(lines, sections, "python")
    assert result == ["before", "a = 1", "after"]


def test_javascript_include():
    """JavaScript // @include works correctly."""
    sections = {
        "greet": NamedSection(name="greet", lines=["console.log('hi');"]),
    }
    lines = ["// @include(greet)"]
    result = resolve_includes(lines, sections, "javascript")
    assert result == ["console.log('hi');"]
