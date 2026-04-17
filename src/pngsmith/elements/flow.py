"""
flow element -- linear chain of labelled boxes with arrows.

Props:
  nodes:     list of {label, color, sublabel?}
  direction: "horizontal" | "vertical"  (default: horizontal)
  region:    [left, bottom, right, top]  (optional -- uses body area if omitted)
  connectors: "arrow" | "line"           (default: arrow)
  node_width:  float (optional)
  node_height: float (optional)
"""

from matplotlib.patches import FancyBboxPatch

from ..context import DrawingContext

DEFAULT_NODE_W = 2.20
DEFAULT_NODE_H = 0.70
ARROW_PAD      = 0.08   # gap between box edge and arrowhead


def render(ctx: DrawingContext, props: dict) -> None:
    ax  = ctx.ax
    p   = ctx.palette
    lyt = ctx.layout

    nodes     = props.get("nodes", [])
    direction = props.get("direction", "horizontal")
    connector = props.get("connectors", "arrow")
    region    = props.get("region")

    if not nodes:
        return

    if region:
        rl, rb, rr, rt = region
    else:
        rl, rb, rr, rt = lyt.body_left, lyt.body_bottom, lyt.body_right, lyt.body_top

    node_w = props.get("node_width",  DEFAULT_NODE_W)
    node_h = props.get("node_height", DEFAULT_NODE_H)
    n      = len(nodes)

    if direction == "horizontal":
        span   = rr - rl
        gap    = (span - n * node_w) / (n - 1) if n > 1 else 0
        cy     = (rb + rt) / 2
        centres = [(rl + node_w / 2 + i * (node_w + gap), cy) for i in range(n)]
    else:
        span   = rt - rb
        gap    = (span - n * node_h) / (n - 1) if n > 1 else 0
        cx_val = (rl + rr) / 2
        centres = [(cx_val, rt - node_h / 2 - i * (node_h + gap)) for i in range(n)]

    for i, (nd, (cx, cy)) in enumerate(zip(nodes, centres)):
        color = p.get(nd.get("color", "teal"), p["teal"]) if isinstance(nd, dict) else p["teal"]
        label = nd.get("label", "") if isinstance(nd, dict) else str(nd)
        sublabel = nd.get("sublabel", "") if isinstance(nd, dict) else ""

        ax.add_patch(FancyBboxPatch(
            (cx - node_w / 2, cy - node_h / 2), node_w, node_h,
            boxstyle="round,pad=0.08",
            facecolor=color, edgecolor="none", zorder=4,
        ))
        ax.text(cx, cy + (0.10 if sublabel else 0), label,
                ha="center", va="center", fontsize=8.5,
                color=p["white"], fontweight="bold", zorder=5)
        if sublabel:
            ax.text(cx, cy - 0.18, sublabel,
                    ha="center", va="center", fontsize=7,
                    color=p["white"], fontstyle="italic", zorder=5)

        # Connector to next node
        if i < n - 1:
            nx, ny = centres[i + 1]
            if direction == "horizontal":
                x0 = cx + node_w / 2 + ARROW_PAD
                x1 = nx - node_w / 2 - ARROW_PAD
                y0 = y1 = cy
            else:
                x0 = x1 = cx
                y0 = cy - node_h / 2 - ARROW_PAD
                y1 = ny + node_h / 2 + ARROW_PAD

            arrow_props = dict(arrowstyle="->" if connector == "arrow" else "-",
                               color=p["ltgray"], lw=1.8)
            ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                        arrowprops=arrow_props, zorder=3)