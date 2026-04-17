"""
DrawingContext -- the interface passed to every element renderer.

No dependency on matplotlib at import time; the `ax` field is typed as Any
so this module can be imported in pure-Python tests without matplotlib present.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class LayoutGuide:
    """Suggested vertical zones within the canvas.

    Elements are not required to stay within these zones, but they provide a
    consistent reference for positioning body content between the chrome.
    """

    title_bottom: float  # y coordinate where the title band ends
    footer_top: float    # y coordinate where the footer begins
    body_left: float     # x margin for body content
    body_right: float    # x margin for body content

    @property
    def body_height(self) -> float:
        return self.title_bottom - self.footer_top

    @property
    def body_width(self) -> float:
        return self.body_right - self.body_left

    @property
    def body_bottom(self) -> float:
        return self.footer_top

    @property
    def body_top(self) -> float:
        return self.title_bottom


@dataclass
class DrawingContext:
    """Passed to every element renderer.

    Carries the matplotlib axes, the resolved palette, canvas dimensions,
    and layout guide. Elements draw to `ax` and read colours from `palette`.
    """

    ax: Any                    # matplotlib.axes.Axes
    palette: dict[str, str]    # name -> hex value (all names already resolved)
    width: float               # canvas width in data units
    height: float              # canvas height in data units
    layout: LayoutGuide

    def colour(self, name: str) -> str:
        """Look up a colour by palette name. Returns hex string."""
        return self.palette[name]