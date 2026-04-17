"""
Unit tests for spec.py

Asserts that the spec parser accepts valid documents and rejects invalid ones.
No matplotlib, no file I/O.
"""

import pytest
from pydantic import ValidationError

from pngsmith.spec import DiagramSpec, ElementSpec


# ── Valid documents ────────────────────────────────────────────────────────

MINIMAL_VALID = {
    "title": "Test Diagram",
    "elements": [{"type": "title_bar", "title": "Test"}],
}


def test_minimal_spec_parses():
    spec = DiagramSpec.model_validate(MINIMAL_VALID)
    assert spec.title == "Test Diagram"
    assert len(spec.elements) == 1


def test_defaults_applied():
    spec = DiagramSpec.model_validate(MINIMAL_VALID)
    assert spec.subtitle == ""
    assert spec.output == ""
    assert spec.width == 16.0
    assert spec.height == 9.0


def test_full_spec_parses():
    raw = {
        "title": "Full Diagram",
        "subtitle": "A subtitle",
        "output": "output/test.png",
        "width": 20.0,
        "height": 11.25,
        "elements": [
            {"type": "title_bar", "title": "Header"},
            {"type": "footer", "lines": [{"text": "Note"}]},
        ],
    }
    spec = DiagramSpec.model_validate(raw)
    assert spec.width == 20.0
    assert len(spec.elements) == 2


def test_element_extra_fields_preserved():
    raw = {
        "title": "T",
        "elements": [
            {
                "type": "columns",
                "id": "my_cols",
                "columns": [{"header": "A", "color": "teal"}],
                "arbitrary_extra": "value",
            }
        ],
    }
    spec = DiagramSpec.model_validate(raw)
    el = spec.elements[0]
    assert el.type == "columns"
    assert el.id == "my_cols"
    assert "arbitrary_extra" in el.props


def test_element_props_includes_all_fields():
    raw = {
        "title": "T",
        "elements": [{"type": "flow", "direction": "horizontal", "nodes": []}],
    }
    spec = DiagramSpec.model_validate(raw)
    props = spec.elements[0].props
    assert props["direction"] == "horizontal"
    assert props["nodes"] == []


# ── Invalid documents ──────────────────────────────────────────────────────

def test_missing_title_raises():
    with pytest.raises(ValidationError) as exc_info:
        DiagramSpec.model_validate({"elements": [{"type": "title_bar"}]})
    assert "title" in str(exc_info.value)


def test_empty_elements_raises():
    with pytest.raises(ValidationError):
        DiagramSpec.model_validate({"title": "T", "elements": []})


def test_unknown_top_level_field_raises():
    with pytest.raises(ValidationError):
        DiagramSpec.model_validate(
            {"title": "T", "elements": [{"type": "x"}], "unknown_field": True}
        )


def test_element_missing_type_raises():
    with pytest.raises(ValidationError):
        DiagramSpec.model_validate(
            {"title": "T", "elements": [{"id": "no_type_here"}]}
        )