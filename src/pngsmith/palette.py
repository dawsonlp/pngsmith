"""
Colour palette for diagram-dsl.

The palette is a closed set. All colour references in specifications and element
renderers use names from this dict. Hex codes must not appear outside this file.
Adding a colour requires a code change here, not a specification change.
"""

from .errors import UnknownColourError

PALETTE: dict[str, str] = {
    "navy":    "#072841",
    "teal":    "#0096C7",
    "blue":    "#3A7DC9",
    "green":   "#1A7A4A",
    "amber":   "#C07800",
    "red":     "#B03020",
    "purple":  "#6B3FA0",
    "white":   "#FFFFFF",
    "bg":      "#F5F7FA",
    "ltgray":  "#DDE3EA",
    "midgray": "#8FA4B8",
    "smoke":   "#E8EDF2",
    "card":    "#EAF1FA",
}


def resolve(name: str) -> str:
    """Return the hex value for a palette colour name.

    Raises UnknownColourError if the name is not in the palette.
    Case-insensitive.
    """
    key = name.lower().strip()
    try:
        return PALETTE[key]
    except KeyError:
        raise UnknownColourError(name)


def resolve_optional(name: str | None, default: str) -> str:
    """Resolve a colour name, returning *default* (a palette name) if name is None."""
    if name is None:
        return resolve(default)
    return resolve(name)