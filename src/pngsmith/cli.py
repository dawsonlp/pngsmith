"""
pngsmith -- Declarative YAML-to-PNG diagram renderer.

QUICK START
-----------
  pngsmith spec.yaml                  # output path taken from 'output:' field in spec
  pngsmith spec.yaml output/slide.png # override output path

SPEC FORMAT
-----------
A spec is a YAML file with the following top-level keys:

  title:    str   (required)   -- diagram title, also used in title_bar element
  subtitle: str                -- secondary line shown below the title band
  output:   str                -- default output path (relative to spec file)
  width:    float  default 16  -- canvas width in inches (also data-coordinate span)
  height:   float  default 9   -- canvas height in inches
  elements: list               -- ordered list of elements to render

Each element has:
  type: str  (required)   -- one of the element types listed below
  id:   str               -- optional label used in error messages

All other keys on an element are passed as props to that element's renderer.

ELEMENT TYPES
-------------
  title_bar   Navy header band across the top.
                Props: title, subtitle

  footer      Horizontal rule with text lines below it.
                Props: lines: [{text, color?, weight?, style?}], y?

  columns     N equal-width phase columns with milestone cards.
                Props: columns: [{header, color, name?, duration?, tag?, cards?}]

  card_grid   M x N grid of coloured status cards.
                Props: cards: [{color, title, lines?, badge?}], cols?

  flow        Linear arrow-connected node chain.
                Props: nodes: [{label, color, sublabel?}],
                       direction: horizontal|vertical,
                       connectors: arrow|line

  spine       Dot-on-a-line timeline.
                Props: nodes: [{label, color}], y?

  callout     Dashed bordered note box.
                Props: region: [left, bottom, right, top],
                       lines: [{text, color?, weight?, style?}],
                       color?, dashed?

  legend      Row of colour swatches with labels.
                Props: items: [{color, label}], y?

  divider     Horizontal rule.
                Props: y, color?, lw?

  canvas      Raw matplotlib escape hatch -- draw anything.
                Props: region: [left, bottom, right, top]  (REQUIRED)
                       code: |          (inline Python, mutually exclusive with script)
                         ax.add_patch(...)
                         ax.text(...)
                       script: path/to/drawing.py   (relative to spec file)
                Inside code/script, these names are injected:
                  ax       -- matplotlib.axes.Axes (draw on this)
                  palette  -- dict of name->hex  (use palette["teal"] etc.)
                  region   -- [left, bottom, right, top] as declared

COLOUR PALETTE
--------------
All color: fields must use one of these palette names:
  navy  teal  blue  green  amber  red  purple
  white  bg  ltgray  midgray  smoke  card

CANVAS ELEMENT -- MATPLOTLIB ESCAPE HATCH
-----------------------------------------
When built-in elements are not enough, use type: canvas to drop down to raw
matplotlib. Declare a region so the renderer can sanity-check layout, then
write drawing code directly:

  - type: canvas
    id: my_custom_box
    region: [0.5, 2.0, 8.0, 6.5]
    code: |
      from matplotlib.patches import FancyArrow
      ax.add_patch(FancyArrow(1.0, 4.0, 3.0, 0, width=0.2,
                              color=palette["teal"]))
      ax.text(2.5, 4.6, "Custom annotation",
              ha="center", fontsize=9, color=palette["navy"])

Or point to a standalone script:

  - type: canvas
    region: [0.5, 2.0, 8.0, 6.5]
    script: drawing/my_chart.py

Rules for canvas code:
  - Draw only to ax (the injected axes).
  - Use palette["name"] for colours -- never hard-code hex.
  - Do NOT call plt.savefig, plt.close, plt.figure, or plt.show.
    These are blocked and will raise an error.
  - Coordinates are in data units matching width/height.

EXIT CODES
----------
  0  success
  1  spec or validation error
  2  element render error
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Optional

import typer

from .errors import DiagramError, ElementRenderError, SpecValidationError
from .renderer import render_file

app = typer.Typer(
    name="pngsmith",
    help=__doc__,
    add_completion=False,
    rich_markup_mode=None,
)


@app.command()
def main(
    spec: Annotated[
        Path,
        typer.Argument(
            help=(
                "Path to the YAML specification file. "
                "Must contain at minimum 'title' and 'elements' keys."
            ),
            show_default=False,
        ),
    ],
    output: Annotated[
        Optional[Path],
        typer.Argument(
            help=(
                "Output PNG path. "
                "If omitted, the 'output:' field inside the spec is used "
                "(resolved relative to the spec file's directory)."
            ),
            show_default=False,
        ),
    ] = None,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", "-v", help="Print the resolved output path on success."),
    ] = False,
) -> None:
    """Render a YAML diagram spec to a PNG file.

    \b
    EXAMPLES
      pngsmith roadmap.yaml
          Render using the output path declared inside the spec.

    \b
      pngsmith roadmap.yaml output/slide.png
          Override the output path on the command line.

    \b
      pngsmith architecture.yaml
          Spec may include a 'canvas' element for raw matplotlib drawing;
          see the CANVAS ELEMENT section in pngsmith --help for details.

    \b
    FULL HELP
      Run:  pngsmith --help
      for all element types, the colour palette, layout coordinates,
      and the canvas escape hatch with inline code examples.
    """
    try:
        out = render_file(spec, output)
        if verbose:
            typer.echo(f"Saved: {out}")
        else:
            typer.echo(f"Saved: {out}")
        raise typer.Exit(0)
    except SpecValidationError as exc:
        typer.echo(f"Validation error: {exc}", err=True)
        raise typer.Exit(1)
    except ElementRenderError as exc:
        typer.echo(f"Render error: {exc}", err=True)
        raise typer.Exit(2)
    except DiagramError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(1)