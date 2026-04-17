"""
columns element -- N equal-width phase/category columns with milestone cards.

Props:
  columns: list of column definitions
    - header:   str              -- coloured header band label
      color:    str              -- palette name for header + borders
      name:     str (optional)   -- subheading below header band
      duration: str (optional)   -- italic text below name
      tag:      {text, color}    -- small status badge
      cards:    list of {id, text}
  top:    float (optional)  -- y of top edge (default: layout.body_top - 0.15)
  bottom: float (optional)  -- y of bottom edge (default: layout.footer_top + 1.20)
"""

from matplotlib.patches import FancyBboxPatch

from ..context import DrawingContext

MARGIN_X    = 0.50   # left/right page margin
COL_GAP     = 0.25   # gap between columns
HEADER_H    = 0.50   # coloured header band height
NAME_OFF    = 0.72   # col top -> phase name centre
DUR_OFF     = 0.94   # col top -> duration centre
BADGE_OFF   = 1.12   # col top -> badge centre
MS_TOP_PAD  = 1.65   # col top -> first card centre
CARD_H      = 0.60   # fixed card height
CARD_GAP    = 0.13   # gap between cards
CARD_MARGIN = 0.18   # left/right inside column
CHIP_OFFSET = 0.24   # from card left edge to chip centre-x
TEXT_OFFSET = 1.08   # from col left to milestone text left


def render(ctx: DrawingContext, props: dict) -> None:
    ax  = ctx.ax
    p   = ctx.palette
    w   = ctx.width
    lyt = ctx.layout

    col_defs = props.get("columns", [])
    if not col_defs:
        return

    top    = props.get("top",    lyt.body_top - 0.15)
    bottom = props.get("bottom", lyt.footer_top + 1.20)
    col_h  = top - bottom

    n      = len(col_defs)
    total  = w - 2 * MARGIN_X
    col_w  = (total - (n - 1) * COL_GAP) / n

    for idx, cd in enumerate(col_defs):
        lx  = MARGIN_X + idx * (col_w + COL_GAP)
        cx  = lx + col_w / 2
        col = p.get(cd.get("color", "teal"), p["teal"])
        bg  = _lighten(cd.get("color", "teal"), p)

        # Column background
        ax.add_patch(FancyBboxPatch(
            (lx, bottom), col_w, col_h,
            boxstyle="round,pad=0.10",
            facecolor=bg, edgecolor=col, linewidth=1.5, zorder=2,
        ))

        # Header band
        ax.add_patch(FancyBboxPatch(
            (lx, top - HEADER_H), col_w, HEADER_H,
            boxstyle="square,pad=0",
            facecolor=col, edgecolor="none", zorder=5,
        ))
        ax.text(cx, top - HEADER_H / 2, cd.get("header", f"Col {idx+1}"),
                ha="center", va="center", fontsize=11,
                color=p["white"], fontweight="bold", zorder=6)

        # Phase name
        if cd.get("name"):
            ax.text(cx, top - NAME_OFF, cd["name"],
                    ha="center", va="center", fontsize=8.5,
                    color=col, fontweight="bold", zorder=6)

        # Duration
        if cd.get("duration"):
            ax.text(cx, top - DUR_OFF, cd["duration"],
                    ha="center", va="center", fontsize=7.5,
                    color=p["midgray"], fontstyle="italic", zorder=6)

        # Status badge
        tag = cd.get("tag")
        if tag:
            tag_text  = tag.get("text", "") if isinstance(tag, dict) else str(tag)
            tag_color = p.get(tag.get("color", "midgray"), p["midgray"]) if isinstance(tag, dict) else p["midgray"]
            ax.text(cx, top - BADGE_OFF, tag_text,
                    ha="center", va="center", fontsize=7,
                    color=tag_color, fontweight="bold", zorder=7,
                    bbox=dict(boxstyle="round,pad=0.25", facecolor=p["white"],
                              edgecolor=tag_color, linewidth=1.0))

        # Milestone cards
        cards = cd.get("cards", [])
        first_cy = top - MS_TOP_PAD - CARD_H / 2
        for i, card in enumerate(cards):
            cy      = first_cy - i * (CARD_H + CARD_GAP)
            card_lx = lx + CARD_MARGIN
            card_w  = col_w - 2 * CARD_MARGIN

            ax.add_patch(FancyBboxPatch(
                (card_lx, cy - CARD_H / 2), card_w, CARD_H,
                boxstyle="round,pad=0.07",
                facecolor=p["white"], edgecolor=col, linewidth=0.9, zorder=4,
            ))

            chip_text = card.get("id", str(i + 1)) if isinstance(card, dict) else str(i + 1)
            ax.text(lx + CHIP_OFFSET, cy, chip_text,
                    ha="left", va="center", fontsize=7,
                    color=col, fontweight="bold", zorder=7,
                    bbox=dict(boxstyle="round,pad=0.18",
                              facecolor=bg, edgecolor=col, linewidth=0.7))

            mtext = card.get("text", "") if isinstance(card, dict) else str(card)
            ax.text(lx + TEXT_OFFSET, cy, mtext,
                    ha="left", va="center", fontsize=7.8,
                    color=p["navy"], zorder=6)


def _lighten(color_name: str, p: dict) -> str:
    """Return a light background colour matching a primary column colour."""
    mapping = {
        "teal":   "card",
        "blue":   "smoke",
        "amber":  "smoke",
        "green":  "smoke",
        "red":    "smoke",
        "purple": "smoke",
    }
    bg_name = mapping.get(color_name.lower(), "smoke")
    return p.get(bg_name, p["smoke"])