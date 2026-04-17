"""
footer element -- horizontal rule with text lines above it.

Props:
  lines: list of {text: str, color?: str, weight?: str}
  y:     float (optional) -- override the y position of the rule
"""

from ..context import DrawingContext

DEFAULT_RULE_Y  = 0.88
LINE_SPACING    = 0.24
FIRST_LINE_OFF  = 0.22   # above rule


def render(ctx: DrawingContext, props: dict) -> None:
    ax = ctx.ax
    p = ctx.palette
    w = ctx.width

    rule_y = props.get("y", DEFAULT_RULE_Y)
    lines  = props.get("lines", [])

    # Horizontal rule
    ax.plot([0.30, w - 0.30], [rule_y, rule_y],
            color=p["ltgray"], lw=0.9, zorder=2)

    # Text lines above rule, bottom-up order matches declaration order
    for i, line in enumerate(lines):
        text   = line.get("text", "") if isinstance(line, dict) else str(line)
        color  = p.get(line.get("color", "midgray"), p["midgray"]) if isinstance(line, dict) else p["midgray"]
        weight = line.get("weight", "normal") if isinstance(line, dict) else "normal"
        style  = "italic" if line.get("style") == "italic" else "normal" if isinstance(line, dict) else "normal"
        y      = rule_y - FIRST_LINE_OFF - i * LINE_SPACING

        ax.text(0.55, y, text,
                ha="left", va="center", fontsize=7.5,
                color=color, fontweight=weight, fontstyle=style, zorder=5)