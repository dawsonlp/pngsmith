"""
Element type registry.
Maps YAML element type names to their render functions.
"""

from .elements import (
    callout,
    card_grid,
    columns,
    divider,
    flow,
    footer,
    legend,
    raw_canvas,
    spine,
    title_bar,
)

REGISTRY: dict = {
    "title_bar": title_bar.render,
    "footer":    footer.render,
    "columns":   columns.render,
    "card_grid": card_grid.render,
    "flow":      flow.render,
    "spine":     spine.render,
    "callout":   callout.render,
    "legend":    legend.render,
    "divider":   divider.render,
    "canvas":    raw_canvas.render,
}