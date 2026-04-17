"""
divider element -- horizontal rule.

Props:
  y:     float           -- vertical position
  color: str (optional)  -- palette name (default: ltgray)
  lw:    float (optional)-- line width (default: 0.9)
"""

from ..context import DrawingContext


def render(ctx: DrawingContext, props: dict) -> None:
    ax = ctx.ax
    p  = ctx.palette
    w  = ctx.width

    y     = props.get("y", ctx.layout.body_top / 2)
    color = p.get(props.get("color", "ltgray"), p["ltgray"])
    lw    = props.get("lw", 0.9)

    ax.plot([0.30, w - 0.30], [y, y], color=color, lw=lw, zorder=2)