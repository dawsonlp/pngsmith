"""
Renderer -- orchestrates spec -> PNG.

Public API:
  render_file(spec_path, output_path)   read YAML, validate, draw, save
  render_spec(spec, output_path)        validate a pre-parsed spec, draw, save
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from pydantic import ValidationError

from .context import DrawingContext, LayoutGuide
from .errors import (
    DiagramError,
    ElementRenderError,
    SpecValidationError,
    UnknownColourError,
    UnknownElementTypeError,
)
from .palette import PALETTE, resolve
from .registry import REGISTRY
from .spec import DiagramSpec

# Fixed layout constants (data units, matching figsize inches 1:1)
TITLE_BAND_H  = 0.52
TITLE_TOP_OFF = 0.10   # space above title band
FOOTER_RULE_Y = 0.88
BODY_MARGIN_X = 0.50


def render_file(spec_path: Path | str, output_path: Path | str | None = None) -> Path:
    """Read a YAML spec file, validate it, render, and save to output_path.

    If output_path is None, the spec's `output` field is used (resolved
    relative to spec_path's directory). Raises DiagramError on any failure.
    Returns the Path of the saved file.
    """
    spec_path = Path(spec_path)
    if not spec_path.exists():
        raise DiagramError(f"Spec file not found: {spec_path}")

    try:
        raw = yaml.safe_load(spec_path.read_text())
    except yaml.YAMLError as exc:
        raise SpecValidationError(f"YAML parse error in {spec_path}: {exc}") from exc

    try:
        spec = DiagramSpec.model_validate(raw)
    except ValidationError as exc:
        raise SpecValidationError(f"Spec validation error in {spec_path}:\n{exc}") from exc

    if output_path is None:
        if not spec.output:
            raise DiagramError(
                "No output path: specify --output on the CLI or set 'output' in the spec."
            )
        out = spec_path.parent / spec.output
    else:
        out = Path(output_path)

    return render_spec(spec, out, spec_dir=spec_path.parent)


def render_spec(spec: DiagramSpec, output_path: Path, spec_dir: Path | None = None) -> Path:
    """Validate colour names + element types, then render.

    spec_dir is used to resolve relative 'script' paths in canvas elements.
    """
    _validate_colour_references(spec)
    _validate_element_types(spec)

    fig, ax = plt.subplots(figsize=(spec.width, spec.height))
    ax.set_xlim(0, spec.width)
    ax.set_ylim(0, spec.height)
    ax.axis("off")
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.set_facecolor(PALETTE["bg"])

    layout = LayoutGuide(
        title_bottom=spec.height - TITLE_TOP_OFF - TITLE_BAND_H - 0.30,
        footer_top=FOOTER_RULE_Y,
        body_left=BODY_MARGIN_X,
        body_right=spec.width - BODY_MARGIN_X,
    )

    ctx = DrawingContext(
        ax=ax,
        palette=dict(PALETTE),
        width=spec.width,
        height=spec.height,
        layout=layout,
    )

    for element in spec.elements:
        renderer_fn = REGISTRY[element.type]
        props = dict(element.props)
        if spec_dir is not None:
            props["_spec_dir"] = spec_dir
        try:
            renderer_fn(ctx, props)
        except (ElementRenderError, DiagramError):
            plt.close(fig)
            raise
        except Exception as exc:
            plt.close(fig)
            raise ElementRenderError(element.id or element.type, exc) from exc

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=180, facecolor=PALETTE["bg"], bbox_inches="tight")
    plt.close(fig)
    return output_path


# ── Validation helpers ──────────────────────────────────────────────────────

def _validate_element_types(spec: DiagramSpec) -> None:
    for el in spec.elements:
        if el.type not in REGISTRY:
            raise UnknownElementTypeError(el.type)


def _validate_colour_references(spec: DiagramSpec) -> None:
    """Walk all element props and resolve any value that looks like a colour name."""
    for el in spec.elements:
        _check_colours_in_value(el.props, el.id or el.type)


def _check_colours_in_value(value: Any, element_id: str) -> None:
    """Recursively check colour fields in props dicts/lists."""
    if isinstance(value, dict):
        for k, v in value.items():
            if k == "color" and isinstance(v, str):
                try:
                    resolve(v)
                except UnknownColourError as exc:
                    raise UnknownColourError(
                        f"{v}' in element '{element_id}"
                    ) from exc
            else:
                _check_colours_in_value(v, element_id)
    elif isinstance(value, list):
        for item in value:
            _check_colours_in_value(item, element_id)