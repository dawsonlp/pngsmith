# Diagram DSL -- Technical Design

**Version**: 1.0
**Status**: Draft
**Author**: Senior Engineer

---

## Scope

This document describes how the Diagram DSL system will be realized in Python 3.13 using
matplotlib and PyYAML. It bridges the architecture defined in `design.md` to the implementation
decisions engineers will make when writing the code.

---

## Technology Choices

| Concern | Choice | Rationale |
|---------|--------|-----------|
| Rendering library | matplotlib 3.x | Already in the tooling venv; no new dependency |
| Specification format | YAML | Already used in this project (slide generation, config) |
| YAML parsing | PyYAML (`yaml.safe_load`) | Already in the tooling venv; `safe_load` prevents arbitrary object instantiation |
| Schema validation | Pydantic v2 dataclasses | Type-safe property objects, clear error messages, no separate schema file needed |
| Canvas code execution | `exec()` with injected locals | Simplest approach; no subprocess overhead; author controls the code statically |
| Package structure | `src/` layout, `pyproject.toml` + hatchling | Consistent with tooling project conventions |
| Test framework | pytest | Already in tooling venv |

---

## Package Layout

```
tooling/diagram_dsl/
├── docs/
│   ├── requirements.md
│   ├── design.md
│   └── technical_design.md
├── src/
│   └── diagram_dsl/
│       ├── __init__.py          # version export
│       ├── errors.py            # DiagramError, UnknownColourError, etc.
│       ├── palette.py           # PALETTE dict + resolve()
│       ├── context.py           # DrawingContext dataclass
│       ├── spec.py              # DiagramSpec, ElementSpec pydantic models
│       ├── registry.py          # element type -> renderer function mapping
│       ├── renderer.py          # render_spec(), render_file() entry points
│       ├── cli.py               # argparse CLI wrapping render_file()
│       └── elements/
│           ├── __init__.py
│           ├── title_bar.py
│           ├── footer.py
│           ├── columns.py
│           ├── card_grid.py
│           ├── flow.py
│           ├── spine.py
│           ├── callout.py
│           ├── legend.py
│           ├── divider.py
│           └── raw_canvas.py
├── tests/
│   ├── unit/
│   │   ├── test_palette.py
│   │   ├── test_spec.py
│   │   └── test_elements.py
│   └── integration/
│       └── test_render.py
├── examples/
│   ├── roadmap.yaml
│   ├── dq_status.yaml
│   └── star_schema.yaml
├── pyproject.toml
└── README.md
```

---

## Palette

```python
# palette.py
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
}

def resolve(name: str) -> str:
    try:
        return PALETTE[name.lower()]
    except KeyError:
        raise UnknownColourError(name)
```

The palette is the only place hex values appear. New entries require a code change. All
element renderers and specifications reference colours by name only.

---

## Specification Schema

The YAML document maps to a pydantic model hierarchy:

```python
# spec.py (illustrative types, not complete code)

class DiagramSpec(BaseModel):
    title: str
    subtitle: str = ""
    output: str = ""          # overridable by CLI; relative to cwd
    width: float = 16.0       # inches
    height: float = 9.0       # inches
    elements: list[ElementSpec]

class ElementSpec(BaseModel):
    type: str
    id: str = ""              # optional; used in error messages
    # All remaining keys are passed as-is to the element renderer
    model_config = ConfigDict(extra="allow")
```

Pydantic validates types at parse time. Unknown colour names are resolved in a second pass
after pydantic validation, so the error message names the element and the bad colour value.

---

## Drawing Context

```python
# context.py
@dataclass
class LayoutGuide:
    title_bottom: float   # y where title band ends (body starts below here)
    footer_top: float     # y where footer starts (body ends above here)
    body_left: float      # x margin
    body_right: float     # x margin

@dataclass
class DrawingContext:
    ax: Any               # matplotlib Axes
    palette: dict[str, str]
    width: float          # figure width in data units (matches xlim)
    height: float         # figure height in data units (matches ylim)
    layout: LayoutGuide
```

The coordinate system is fixed: `xlim = (0, width)`, `ylim = (0, height)`. All elements work
in this space. The data units map directly to layout coordinates (e.g. width=16, height=9
means the canvas is 16x9 in data coords, matching the figsize in inches at 1:1).

---

## Element Renderer Signature

Every element module exposes a single function:

```python
def render(ctx: DrawingContext, props: dict) -> None:
    ...
```

The registry maps type names to these functions:

```python
# registry.py
REGISTRY: dict[str, Callable] = {
    "title_bar":  title_bar.render,
    "footer":     footer.render,
    "columns":    columns.render,
    "card_grid":  card_grid.render,
    "flow":       flow.render,
    "spine":      spine.render,
    "callout":    callout.render,
    "legend":     legend.render,
    "divider":    divider.render,
    "canvas":     raw_canvas.render,
}
```

---

## Standard Element Property Schemas

### title_bar

```yaml
type: title_bar
title: "My Diagram"
subtitle: "Supporting context"     # optional
```

Renders: navy banner across full width at top of canvas. Title in white bold, subtitle in
midgray italic below. Height is fixed by the renderer (not author-specified).

### footer

```yaml
type: footer
lines:
  - text: "Primary note"
    weight: bold
  - text: "Secondary note"
    color: midgray
```

Renders: horizontal rule at bottom of body area, text lines above it.

### columns

```yaml
type: columns
columns:
  - header: "Phase 1"
    color: teal
    name: "Discovery"
    tag: {text: "CURRENT", color: green}
    duration: "Q1 2026"
    cards:
      - {id: D1, text: "First milestone"}
      - {id: D2, text: "Second milestone"}
  - header: "Phase 2"
    color: blue
    ...
```

Renders: N equal-width columns with coloured header bands, phase name, optional tag badge,
and a stack of milestone cards with ID chips. Column count is inferred from the list length.
Card heights are calculated from available vertical space divided by the maximum card count
across all columns, so all columns have the same card height.

### card_grid

```yaml
type: card_grid
cols: 3
cards:
  - color: green
    title: "verified"
    lines:
      - "Data confirmed from authoritative source"
      - "Passes all validation checks"
    badge: "green indicator icon"
```

Renders: grid of equal-sized status/info cards with coloured header bands.

### flow

```yaml
type: flow
direction: horizontal    # or vertical
region: [left, bottom, right, top]
nodes:
  - {label: "Source", color: teal}
  - {label: "Transform", color: blue}
  - {label: "Serve", color: green}
connectors: arrow        # or line
```

Renders: a chain of labelled boxes connected by arrows in the given direction.

### spine

```yaml
type: spine
y: 1.65
nodes:
  - {color: teal, label: "1"}
  - {color: blue, label: "2"}
  - {color: amber, label: "3"}
```

Renders: horizontal line with coloured circle nodes, arrows between them.

### callout

```yaml
type: callout
region: [left, bottom, right, top]
color: blue
lines:
  - {text: "Primary text", weight: bold}
  - {text: "Secondary text", color: midgray}
```

Renders: bordered (dashed) box with text lines inside.

### divider

```yaml
type: divider
y: 4.5
color: ltgray
```

Renders: horizontal line at the given y position.

### legend

```yaml
type: legend
region: [left, bottom, right, top]
items:
  - {color: teal,  label: "Category A"}
  - {color: blue,  label: "Category B"}
```

Renders: row of coloured swatches with text labels.

### canvas (escape hatch)

```yaml
type: canvas
id: star_schema_body
region: [0.5, 0.8, 15.5, 7.2]
code: |
  import numpy as np
  cx, cy = (region[0]+region[2])/2, (region[1]+region[3])/2
  for angle in np.linspace(0, 2*np.pi, 7, endpoint=False):
      x = cx + 3.0 * np.cos(angle)
      y = cy + 1.8 * np.sin(angle)
      ax.add_patch(FancyBboxPatch((x-0.6, y-0.25), 1.2, 0.5,
                                   boxstyle="round,pad=0.05",
                                   facecolor=palette["blue"],
                                   edgecolor="none", zorder=4))
```

The canvas element executes `code` with these names injected:
- `ax` -- the shared matplotlib axes
- `palette` -- the resolved palette dict
- `region` -- the `[left, bottom, right, top]` bounds tuple
- `FancyBboxPatch` -- pre-imported for convenience (common in existing scripts)
- `plt` -- matplotlib.pyplot (for Circle, etc., but NOT savefig/close/figure)

The code may also reference `script: path/to/file.py` instead of inline `code`. The file is
read and executed with the same injected names. Relative paths resolve from the spec file's
directory.

---

## Renderer Algorithm

```
render_file(spec_path, output_path):
    raw = yaml.safe_load(spec_path.read_text())
    spec = DiagramSpec.model_validate(raw)       # pydantic validation
    validate_colours(spec)                        # second pass: resolve all colour names
    validate_element_types(spec)                  # all types must be in REGISTRY

    fig, ax = plt.subplots(figsize=(spec.width, spec.height))
    ax.set_xlim(0, spec.width)
    ax.set_ylim(0, spec.height)
    ax.axis("off")
    fig.patch.set_facecolor(palette["bg"])
    ax.set_facecolor(palette["bg"])

    ctx = DrawingContext(ax, palette, spec.width, spec.height, compute_layout(spec))

    for element in spec.elements:
        renderer_fn = REGISTRY[element.type]
        try:
            renderer_fn(ctx, element.model_extra | element.model_dump())
        except Exception as e:
            plt.close(fig)
            raise ElementRenderError(element.id or element.type, e) from e

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=180, facecolor=palette["bg"], bbox_inches="tight")
    plt.close(fig)
```

The `plt.close(fig)` on error ensures the figure does not leak into the next render call
(important in test environments where multiple renders happen in one process).

---

## Canvas Code Execution

```python
# raw_canvas.py
def render(ctx: DrawingContext, props: dict) -> None:
    region = props["region"]   # [left, bottom, right, top]
    code = _resolve_code(props, spec_dir=props.get("_spec_dir"))

    local_vars = {
        "ax":           ctx.ax,
        "palette":      ctx.palette,
        "region":       region,
        "FancyBboxPatch": FancyBboxPatch,
        "plt":          _SafePlt(),   # wrapper that blocks savefig/close/figure
    }
    try:
        exec(compile(code, "<canvas>", "exec"), {}, local_vars)
    except Exception as e:
        raise ElementRenderError(props.get("id", "canvas"), e) from e
```

`_SafePlt` is a thin proxy around `matplotlib.pyplot` that raises `CanvasViolationError` if
`savefig`, `close`, or `figure` are called. This satisfies constraint D-02.

---

## Testing Strategy

### Unit tests (no I/O, no matplotlib rendering)

| Test | Asserts |
|------|---------|
| `test_palette_resolve_known_name` | Returns correct hex value |
| `test_palette_reject_unknown_name` | Raises `UnknownColourError` with the name |
| `test_spec_valid_document` | Parses without error |
| `test_spec_unknown_element_type` | Raises `UnknownElementTypeError` |
| `test_spec_unknown_colour_name` | Raises `UnknownColourError` at validation time, not render time |
| `test_canvas_blocked_savefig` | `_SafePlt.savefig()` raises `CanvasViolationError` |

These tests have no matplotlib dependency and no file I/O.

### Integration tests (render to file)

| Test | Asserts |
|------|---------|
| `test_render_produces_png` | Output file exists and is non-empty |
| `test_render_example_roadmap` | Renders without error using `examples/roadmap.yaml` |
| `test_render_element_error_no_partial_output` | After element failure, output file does not exist |
| `test_render_canvas_inline_code` | Canvas with inline code produces output without error |
| `test_render_canvas_script_file` | Canvas with `script:` reference produces output without error |

Integration tests use `tmp_path` from pytest and do not write to the project output directory.

---

## CLI Design

```
diagram-dsl <spec.yaml> [output.png]

Arguments:
  spec.yaml    Path to the YAML specification (required)
  output.png   Output path (optional; overrides spec `output` field)

Exit codes:
  0  Success
  1  Validation error (spec invalid)
  2  Render error (element failed during drawing)
```

Registered as a console script in pyproject.toml:

```toml
[project.scripts]
diagram-dsl = "diagram_dsl.cli:main"
```

---

## pyproject.toml Summary

```toml
[project]
name = "diagram-dsl"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "matplotlib",
    "pyyaml",
    "pydantic>=2",
]

[project.optional-dependencies]
dev = ["pytest"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/diagram_dsl"]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
```

---

## Construction Order

Following the mandatory construction order from RULES.md:

1. `errors.py` -- exception hierarchy (no dependencies)
2. `palette.py` -- domain object, no matplotlib
3. `spec.py` -- pydantic spec models, no matplotlib
4. `context.py` -- DrawingContext dataclass, no matplotlib
5. `registry.py` -- empty registry dict, populated after elements exist
6. Unit tests for palette and spec (run against pure domain code)
7. Element renderers in `elements/` -- one file per element type
8. `raw_canvas.py` -- canvas element with `_SafePlt` wrapper
9. `renderer.py` -- orchestrates the above
10. Integration tests using rendered files
11. `cli.py` -- thin argparse wrapper
12. `pyproject.toml` -- package configuration
13. Example YAML files and README