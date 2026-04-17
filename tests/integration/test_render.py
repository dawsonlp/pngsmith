"""
Integration tests for the renderer.

These tests exercise the full pipeline: YAML -> validation -> matplotlib draw -> PNG file.
They require matplotlib (no Testcontainers needed).
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from pngsmith.errors import SpecValidationError, UnknownColourError, UnknownElementTypeError
from pngsmith.renderer import render_file, render_spec
from pngsmith.spec import DiagramSpec


# ── Fixtures ───────────────────────────────────────────────────────────────

@pytest.fixture()
def tmp_output(tmp_path: Path) -> Path:
    return tmp_path / "out.png"


def _write_spec(tmp_path: Path, content: str) -> Path:
    p = tmp_path / "spec.yaml"
    p.write_text(textwrap.dedent(content))
    return p


# ── Happy-path: each element type renders without error ───────────────────

ELEMENT_CASES = [
    ("title_bar", """
        title: Test
        elements:
          - type: title_bar
            title: "My Title"
    """),
    ("footer", """
        title: Test
        elements:
          - type: footer
            lines:
              - text: "Note text"
    """),
    ("divider", """
        title: Test
        elements:
          - type: divider
            y: 4.5
    """),
    ("legend", """
        title: Test
        elements:
          - type: legend
            items:
              - {color: teal, label: "Source A"}
              - {color: blue, label: "Source B"}
    """),
    ("flow_horizontal", """
        title: Test
        elements:
          - type: flow
            direction: horizontal
            nodes:
              - {label: "Step 1", color: teal}
              - {label: "Step 2", color: blue}
    """),
    ("spine", """
        title: Test
        elements:
          - type: spine
            y: 1.0
            nodes:
              - {label: "1", color: teal}
              - {label: "2", color: blue}
    """),
    ("callout", """
        title: Test
        elements:
          - type: callout
            region: [1.0, 2.0, 6.0, 4.0]
            lines:
              - {text: "A note", color: navy}
    """),
    ("columns", """
        title: Test
        elements:
          - type: columns
            columns:
              - header: "Phase 1"
                color: teal
                cards:
                  - {id: "M1", text: "Milestone one"}
    """),
    ("card_grid", """
        title: Test
        elements:
          - type: card_grid
            cols: 2
            cards:
              - {color: teal, title: "Score", lines: ["90%"]}
              - {color: blue, title: "Risk",  lines: ["Low"]}
    """),
]


@pytest.mark.parametrize("name,spec_yaml", ELEMENT_CASES)
def test_element_renders_to_file(name, spec_yaml, tmp_path, tmp_output):
    spec_file = _write_spec(tmp_path, spec_yaml)
    result = render_file(spec_file, tmp_output)
    assert result.exists(), f"PNG not created for element '{name}'"
    assert result.stat().st_size > 1000, f"PNG suspiciously small for element '{name}'"


# ── Error cases ───────────────────────────────────────────────────────────

def test_unknown_element_type_raises(tmp_path, tmp_output):
    spec_file = _write_spec(tmp_path, """
        title: T
        elements:
          - type: does_not_exist
    """)
    with pytest.raises(UnknownElementTypeError):
        render_file(spec_file, tmp_output)


def test_unknown_colour_raises(tmp_path, tmp_output):
    spec_file = _write_spec(tmp_path, """
        title: T
        elements:
          - type: legend
            items:
              - {color: ultraviolet, label: "Bad"}
    """)
    with pytest.raises(UnknownColourError):
        render_file(spec_file, tmp_output)


def test_invalid_yaml_raises(tmp_path, tmp_output):
    spec_file = tmp_path / "spec.yaml"
    spec_file.write_text("title: [unclosed bracket")
    with pytest.raises(SpecValidationError):
        render_file(spec_file, tmp_output)


def test_missing_spec_file_raises(tmp_path, tmp_output):
    from pngsmith.errors import DiagramError
    with pytest.raises(DiagramError):
        render_file(tmp_path / "nonexistent.yaml", tmp_output)


def test_output_dir_created_automatically(tmp_path):
    spec_file = _write_spec(tmp_path, """
        title: T
        elements:
          - type: divider
            y: 4.0
    """)
    nested_out = tmp_path / "deep" / "nested" / "out.png"
    result = render_file(spec_file, nested_out)
    assert result.exists()