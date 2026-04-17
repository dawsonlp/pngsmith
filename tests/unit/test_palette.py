"""
Unit tests for palette.py

These tests assert domain rules: known names resolve, unknown names error.
No matplotlib, no file I/O.
"""

import pytest

from pngsmith.palette import resolve, resolve_optional, PALETTE
from pngsmith.errors import UnknownColourError


def test_resolve_known_name_returns_hex():
    assert resolve("navy") == "#072841"


def test_resolve_is_case_insensitive():
    assert resolve("NAVY") == resolve("navy")
    assert resolve("Teal") == resolve("teal")


def test_resolve_all_palette_names_succeed():
    for name in PALETTE:
        result = resolve(name)
        assert result.startswith("#"), f"Expected hex for '{name}', got '{result}'"


def test_resolve_unknown_name_raises():
    with pytest.raises(UnknownColourError) as exc_info:
        resolve("hotpink")
    assert "hotpink" in str(exc_info.value)


def test_resolve_unknown_name_carries_name_attribute():
    with pytest.raises(UnknownColourError) as exc_info:
        resolve("chartreuse")
    assert exc_info.value.name == "chartreuse"


def test_resolve_optional_with_none_returns_default():
    result = resolve_optional(None, "navy")
    assert result == resolve("navy")


def test_resolve_optional_with_name_returns_that_colour():
    result = resolve_optional("teal", "navy")
    assert result == resolve("teal")


def test_resolve_optional_unknown_default_raises():
    with pytest.raises(UnknownColourError):
        resolve_optional(None, "doesnotexist")