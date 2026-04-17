"""
canvas element -- raw matplotlib escape hatch.

Executes arbitrary drawing code within a declared region, with ax, palette,
and region injected. Forbidden operations (savefig, close, figure) are
intercepted by _SafePlt.

Props:
  region: [left, bottom, right, top]   -- bounding box for the custom drawing
  code:   str                          -- inline Python code (mutually exclusive with script)
  script: str                          -- path to a .py file (relative to spec dir)
  id:     str (optional)               -- used in error messages
"""

from __future__ import annotations

from pathlib import Path

from matplotlib.patches import FancyBboxPatch
import matplotlib.pyplot as _plt

from ..context import DrawingContext
from ..errors import CanvasViolationError, ElementRenderError


class _SafePlt:
    """Proxy around matplotlib.pyplot that blocks figure-lifecycle calls."""

    def __getattr__(self, name: str):
        if name in ("savefig", "close", "figure", "show"):
            def _blocked(*args, **kwargs):
                raise CanvasViolationError(name)
            return _blocked
        return getattr(_plt, name)


def render(ctx: DrawingContext, props: dict) -> None:
    region = props.get("region")
    if not region:
        raise ElementRenderError(
            props.get("id", "canvas"),
            ValueError("canvas element requires a 'region' property: [left, bottom, right, top]"),
        )

    code = _resolve_code(props)
    element_id = props.get("id", "canvas")

    local_vars: dict = {
        "ax":            ctx.ax,
        "palette":       ctx.palette,
        "region":        region,
        "FancyBboxPatch": FancyBboxPatch,
        "plt":           _SafePlt(),
    }

    try:
        exec(compile(code, f"<canvas:{element_id}>", "exec"), {}, local_vars)  # noqa: S102
    except CanvasViolationError:
        raise
    except Exception as exc:
        raise ElementRenderError(element_id, exc) from exc


def _resolve_code(props: dict) -> str:
    if "code" in props and "script" in props:
        raise ElementRenderError(
            props.get("id", "canvas"),
            ValueError("canvas element must specify either 'code' or 'script', not both."),
        )
    if "code" in props:
        return props["code"]
    if "script" in props:
        spec_dir = props.get("_spec_dir", Path.cwd())
        script_path = Path(spec_dir) / props["script"]
        if not script_path.exists():
            raise ElementRenderError(
                props.get("id", "canvas"),
                FileNotFoundError(f"Canvas script not found: {script_path}"),
            )
        return script_path.read_text()
    raise ElementRenderError(
        props.get("id", "canvas"),
        ValueError("canvas element requires either 'code' or 'script'."),
    )