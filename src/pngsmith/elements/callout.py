"""
callout element -- bordered note box with text lines.

Props:
  region: [left, bottom, right, top]
  color:  str (optional, default: ltgray)  -- border colour
  lines:  list of {text, weight?, color?, style?}
  dashed: bool (optional, default: true)   -- dashed border
"""

from matplotlib.patches import FancyBboxPatch

from ..context import DrawingContext

PADDING_X = 0.18
LINE_H    = 0.24


def render(ctx: DrawingContext, props: dict) -> None:
    ax = ctx.ax
    p  = ctx.palette

    region = props.get("region")
    if not region:
        return
    rl, rb, rr, rt = region
    box_w = rr - rl
    box_h = rt - rb
    cx    = (rl + rr) / 2

    color  = p.get(props.get("color", "ltgray"), p["ltgray"])
    dashed = props.get("dashed", True)
    lines  = props.get("lines", [])

    ax.add_patch(FancyBboxPatch(
        (rl, rb), box_w, box_h,
        boxstyle="round,pad=0.07",
        facecolor=p["white"], edgecolor=color,
        linewidth=0.9, linestyle="--" if dashed else "-", zorder=4,
    ))

    # Centre lines vertically in box
    n_lines = len(lines)
    total_h = (n_lines - 1) * LINE_H
    start_y = (rb + rt) / 2 + total_h / 2

    for i, line in enumerate(lines):
        text   = line.get("text", "") if isinstance(line, dict) else str(line)
        weight = line.get("weight", "normal") if isinstance(line, dict) else "normal"
        col    = p.get(line.get("color", "navy"), p["navy"]) if isinstance(line, dict) else p["navy"]
        style  = line.get("style", "normal") if isinstance(line, dict) else "normal"
        y      = start_y - i * LINE_H

        ax.text(cx, y, text,
                ha="center", va="center", fontsize=7.5,
                color=col, fontweight=weight, fontstyle=style, zorder=6)