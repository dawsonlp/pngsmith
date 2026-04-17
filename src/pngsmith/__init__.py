"""diagram-dsl: declarative YAML-to-PNG diagram renderer."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("diagram-dsl")
except PackageNotFoundError:
    __version__ = "dev"

from .renderer import render_file, render_spec

__all__ = ["render_file", "render_spec", "__version__"]