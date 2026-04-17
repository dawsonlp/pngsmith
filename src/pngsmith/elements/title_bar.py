"""
title_bar element -- navy banner with title and optional subtitle.

Props:
  title:    str  (required) -- large white bold text
  subtitle: str  (optional) -- smaller midgray italic text below the band
"""

from matplotlib.patches import FancyBboxPatch

from ..context import DrawingContext

BAND_HEIGHT = 0.52   # fraction of data units
TITLE_Y_OFF = 0.26   # from top of band to title centre
SUB_Y_OFF   = 0.72   # from top of band to subtitle centre


def render(ctx: DrawingContext, props: dict) -> None:
    ax = ctx.ax
    p = ctx.palette
    w = ctx.width
    h = ctx.height

    title    = props["title"]
    subtitle = props.get("subtitle", ctx.__dict__.get("_spec_subtitle", ""))

    top = h - 0.10

    # Navy band
    ax.add_patch(FancyBboxPatch(
        (0.30, top - BAND_HEIGHT), w - 0.60, BAND_HEIGHT,
        boxstyle="round,pad=0.06",
        facecolor=p["navy"], edgecolor="none", zorder=3,
    ))

    # Title text
    ax.text(w / 2, top - TITLE_Y_OFF, title,
            ha="center", va="center", fontsize=12,
            color=p["white"], fontweight="bold", zorder=5)

    # Subtitle (below band, in body area)
    if subtitle:
        ax.text(w / 2, top - SUB_Y_OFF, subtitle,
                ha="center", va="center", fontsize=8,
                color=p["midgray"], fontstyle="italic", zorder=5)