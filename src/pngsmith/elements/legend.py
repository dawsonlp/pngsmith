"""
legend element -- row of coloured swatches with labels.

Props:
  items:  list of {color, label}
  region: [left, bottom, right, top] (optional)
  y:      float (optional) -- vertical centre; ignored if region provided
"""

from matplotlib.patches import FancyBboxPatch

from ..context import DrawingContext

SWATCH_W = 0.30
SWATCH_H = 0.22
GAP_X    = 0.60   # gap between swatch right edge and next swatch left
TEXT_OFF = 0.18   # from swatch right to text left


def render(ctx: DrawingContext, props: dict) -> None:
    ax = ctx.ax
    p  = ctx.palette
    w  = ctx.width

    items  = props.get("items", [])
    region = props.get("region")

    if not items:
        return

    if region:
        rl, rb, rr, rt = region
        cx = (rl + rr) / 2
        y  = (rb + rt) / 2
    else:
        y  = props.get("y", ctx.layout.footer_top + 0.40)
        cx = w / 2

    # Measure total width to centre the row
    n = len(items)
    # Each item: swatch + gap_after_swatch + text (~0.8 est) + item_gap
    ITEM_GAP   = 0.30
    TEXT_W_EST = 1.20
    total = n * (SWATCH_W + TEXT_OFF + TEXT_W_EST) + (n - 1) * ITEM_GAP
    start_x = cx - total / 2

    x = start_x
    for item in items:
        color = p.get(item.get("color", "teal"), p["teal"]) if isinstance(item, dict) else p["teal"]
        label = item.get("label", "") if isinstance(item, dict) else str(item)

        ax.add_patch(FancyBboxPatch(
            (x, y - SWATCH_H / 2), SWATCH_W, SWATCH_H,
            boxstyle="round,pad=0.03",
            facecolor=color, edgecolor="none", zorder=5,
        ))
        ax.text(x + SWATCH_W + TEXT_OFF, y, label,
                ha="left", va="center", fontsize=8,
                color=p["navy"], zorder=5)

        x += SWATCH_W + TEXT_OFF + TEXT_W_EST + ITEM_GAP