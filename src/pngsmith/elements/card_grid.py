"""
card_grid element -- grid of equal-sized status/info cards.

Props:
  cards: list of card definitions
    - color:  str           -- palette name for border + header band
      title:  str           -- large text in header band
      lines:  list[str]     -- body text lines
      badge:  str (optional)-- small pill label at bottom of card
  cols:   int (optional)    -- number of columns (default: auto from card count)
  top:    float (optional)  -- override top y
  bottom: float (optional)  -- override bottom y
"""

from matplotlib.patches import FancyBboxPatch

from ..context import DrawingContext

MARGIN_X   = 0.40
CARD_GAP_X = 0.20
CARD_GAP_Y = 0.20
BAND_H     = 0.48
BODY_PAD   = 0.18


def render(ctx: DrawingContext, props: dict) -> None:
    ax  = ctx.ax
    p   = ctx.palette
    w   = ctx.width
    lyt = ctx.layout

    cards   = props.get("cards", [])
    n_cards = len(cards)
    if not n_cards:
        return

    n_cols  = props.get("cols", min(n_cards, 3))
    n_rows  = -(-n_cards // n_cols)   # ceiling division

    top    = props.get("top",    lyt.body_top - 0.15)
    bottom = props.get("bottom", lyt.footer_top + 0.20)

    total_w = w - 2 * MARGIN_X
    card_w  = (total_w - (n_cols - 1) * CARD_GAP_X) / n_cols
    total_h = top - bottom
    card_h  = (total_h - (n_rows - 1) * CARD_GAP_Y) / n_rows

    for i, card in enumerate(cards):
        row = i // n_cols
        col = i %  n_cols

        lx = MARGIN_X + col * (card_w + CARD_GAP_X)
        ty = top - row * (card_h + CARD_GAP_Y)
        cx = lx + card_w / 2

        accent = p.get(card.get("color", "teal"), p["teal"])

        # Card outline
        ax.add_patch(FancyBboxPatch(
            (lx, ty - card_h), card_w, card_h,
            boxstyle="round,pad=0.08",
            facecolor=p["white"], edgecolor=accent, linewidth=2.0, zorder=4,
        ))

        # Header band
        ax.add_patch(FancyBboxPatch(
            (lx, ty - BAND_H), card_w, BAND_H,
            boxstyle="square,pad=0",
            facecolor=accent, edgecolor="none", zorder=5,
        ))
        ax.text(cx, ty - BAND_H / 2, card.get("title", ""),
                ha="center", va="center", fontsize=13,
                color=p["white"], fontweight="bold", zorder=6)

        # Body lines
        lines = card.get("lines", [])
        for j, line in enumerate(lines):
            text = line if isinstance(line, str) else line.get("text", "")
            ax.text(cx, ty - BAND_H - BODY_PAD - j * 0.26, text,
                    ha="center", va="top", fontsize=8.5,
                    color=p["navy"], zorder=6)

        # Badge
        badge = card.get("badge")
        if badge:
            ax.text(cx, ty - card_h + 0.28, badge,
                    ha="center", va="center", fontsize=7.5,
                    color=accent, fontweight="bold", zorder=7,
                    bbox=dict(boxstyle="round,pad=0.22",
                              facecolor=p["white"], edgecolor=accent, linewidth=0.8))