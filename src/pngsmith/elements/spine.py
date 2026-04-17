"""
spine element -- horizontal timeline with numbered/labelled dots and arrows.

Props:
  y:     float                      -- y position of the spine line
  nodes: list of {label, color}     -- one dot per phase/step
"""

import matplotlib.pyplot as plt

from ..context import DrawingContext

DOT_R = 0.20


def render(ctx: DrawingContext, props: dict) -> None:
    ax = ctx.ax
    p  = ctx.palette
    w  = ctx.width

    nodes = props.get("nodes", [])
    y     = props.get("y", ctx.layout.footer_top + 0.55)

    if not nodes:
        return

    n = len(nodes)
    # Space dots evenly between margins
    margin = 0.80
    span   = w - 2 * margin
    xs     = [margin + i * span / (n - 1) for i in range(n)] if n > 1 else [w / 2]

    # Spine line
    ax.plot([xs[0], xs[-1]], [y, y], color=p["ltgray"], lw=2.5, zorder=2)

    # Arrows between dots
    for i in range(n - 1):
        x0 = xs[i]   + DOT_R + 0.05
        x1 = xs[i+1] - DOT_R - 0.05
        ax.annotate("", xy=(x1, y), xytext=(x0, y),
                    arrowprops=dict(arrowstyle="->", color=p["midgray"], lw=1.8),
                    zorder=3)

    # Dots + labels
    for nd, x in zip(nodes, xs):
        color = p.get(nd.get("color", "teal"), p["teal"]) if isinstance(nd, dict) else p["teal"]
        label = nd.get("label", "") if isinstance(nd, dict) else str(nd)
        ax.add_patch(plt.Circle((x, y), DOT_R, color=color, zorder=6))
        ax.text(x, y, label,
                ha="center", va="center", fontsize=8.5,
                color=p["white"], fontweight="bold", zorder=7)