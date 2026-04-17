# pngsmith -- Compositing Architecture Design (v2)

**Version**: 2.0
**Status**: Draft
**Author**: Architect
**Supersedes**: design.md (v1, matplotlib-only rendering)

---

## Motivation

Version 1 uses matplotlib as the sole rendering backend. Matplotlib is designed for data
visualisation plots, not document layout. In practice, the v1 design requires working around
matplotlib's model: coordinate axes are repurposed as a canvas, patches replace shapes, and
text rendering has no font discovery or rich-text support. The result is usable but the
implementation fights the library.

The v2 design replaces the single-backend model with a compositing architecture:

- A **layout engine** owns the master canvas (SVG) and allocates rectangular regions to elements
- Each element renders into its allocated region using any **region renderer backend**
- Backends can be mixed: vector elements use drawsvg; chart elements use matplotlib
- The layout engine composites all region outputs into the final SVG

The YAML specification format, palette, element registry, and CLI are **unchanged**.

---

## Scope

This document defines component boundaries, interfaces, and constraints for the v2
compositing architecture. It does not specify library versions, file naming, or test strategy.

---

## Components

### 1. Specification (unchanged from v1)

The specification format is unchanged. A YAML document contains a diagram-level header and an
ordered list of element declarations. No coordinates, no colour hex codes, no drawing commands.

The specification does not know which backend will render any given element. Backend selection
is an implementation decision.

### 2. Palette (unchanged from v1)

The palette is a closed, named set of colours owned by the system. All specifications resolve
colour names against the palette at parse time. The palette has no dependency on any rendering
library.

### 3. Layout Engine

The layout engine replaces the v1 renderer. It is responsible for:

- Constructing the master SVG canvas at the declared width and height
- Computing a bounding box (rectangular region) for each element based on declaration order,
  element type, and layout guides
- For each element: instantiating a RegionContext and dispatching to the element's render function
- Receiving each element's rendering output and compositing it into the master SVG
- Validating the complete specification before any rendering begins (D-03 carries forward)
- Writing the final SVG to the output path

The layout engine does not contain drawing logic. It allocates space and composites outputs.

### 4. RegionContext

The RegionContext is the interface between the layout engine and element renderers. It replaces
the v1 DrawingContext.

A RegionContext carries:

- The **region bounds**: (left, bottom, right, top) in master canvas coordinates
- The **resolved palette**: name -> hex value
- A **drawing surface** appropriate to the backend (see Backend Abstraction below)
- A **layout guide**: suggested sub-zones within the region (title strip, body, footer strip)

Elements draw into the region using the drawing surface. They must not draw outside their
declared region bounds. They must not modify the master canvas directly.

### 5. Element (interface change)

The element rendering contract changes from v1 in one respect:

- v1: `render(ctx: DrawingContext, props: dict) -> None`
  where ctx carries matplotlib axes
- v2: `render(ctx: RegionContext, props: dict) -> RegionOutput`
  where ctx carries a backend-specific drawing surface and RegionOutput is the compositable result

An element receives its RegionContext, draws into the surface, and returns a RegionOutput. The
layout engine composites the RegionOutput into the master SVG.

The element contract is otherwise the same: draw only within the allocated region, no side
effects, no file I/O.

**Element types do not change.** The element vocabulary (title_bar, footer, columns, etc.) is
identical to v1. Their props schemas are identical. Only the drawing API changes internally.

### 6. Backend Abstraction

A backend is a rendering surface + serialisation pair. The layout engine does not know which
backend an element uses. The element chooses its backend, or the registry maps element types
to default backends.

Two backends are defined in v2:

#### Backend A: Vector (drawsvg)

- The drawing surface is a drawsvg Group element
- The element uses the drawsvg API: `group.append(draw.Rectangle(...))`, `group.append(draw.Text(...))`
- RegionOutput is the drawsvg Group, which the layout engine inserts into the master SVG at
  the element's position using an SVG `<g transform="translate(x, y)">` wrapper
- This backend produces resolution-independent vector output
- All built-in elements (title_bar, footer, columns, card_grid, flow, spine, callout, legend,
  divider) use this backend by default

#### Backend B: Raster (matplotlib)

- The drawing surface is a matplotlib Figure and Axes, sized to the region dimensions
- The element (or canvas code) uses the matplotlib API
- RegionOutput is a PNG byte buffer produced by `fig.savefig(buffer, format="png", dpi=...)`
- The layout engine embeds the PNG as an SVG `<image>` element at the region position, using
  base64 encoding
- This backend produces resolution-dependent raster output within a vector SVG frame
- The `canvas` element uses this backend when the user's inline code or script calls matplotlib

The two backends can be mixed freely within a single diagram. A columns element uses Backend A;
a canvas element containing a bar chart uses Backend B.

### 7. RegionOutput

A RegionOutput is an opaque value returned by an element renderer and consumed by the layout
engine. The layout engine does not inspect its contents beyond the type tag.

Two concrete RegionOutput types:

- `VectorOutput(group: drawsvg.Group)` -- placed as SVG element at region origin
- `RasterOutput(data: bytes, width: float, height: float)` -- placed as SVG `<image>` element

The layout engine is the only code that constructs the final SVG. Element renderers never touch
the master canvas.

### 8. Canvas Element (escape hatch -- updated)

The canvas element retains its role as the declarative-to-imperative escape hatch. Its contract
changes in v2 to reflect the backend abstraction:

- Canvas code may declare `backend: vector` (default) or `backend: raster`
- With `backend: vector`: the injected names are `group` (a drawsvg Group), `palette`, `region`
- With `backend: raster`: the injected names are `ax` (matplotlib axes), `palette`, `region`
- Canvas code in raster mode must not call figure-lifecycle functions (savefig, close, figure, show)
- Canvas code in vector mode must not produce side effects outside the group

Backward-compatible default: canvas elements with no `backend:` key and code that references
`ax` are treated as `backend: raster`.

### 9. Layout Engine (Output Formats)

The v2 layout engine supports two output formats:

- **SVG** (`.svg`): The native format. Produced directly, losslessly.
- **PNG** (`.png`): Produced by converting the SVG through cairosvg at a declared DPI.
  Default DPI is 180.

The output format is inferred from the output file extension. If both are needed, the spec
can declare `output_svg:` and `output_png:` alongside the primary `output:` field.

### 10. CLI (unchanged from v1)

The CLI interface is unchanged: `pngsmith spec.yaml [output.png]`. The output file extension
controls the output format.

---

## Interfaces

### Layout Engine -> Element (v2)

```
render(ctx: RegionContext, props: dict) -> RegionOutput
raises: ElementRenderError(element_id, cause)
```

### Layout Engine -> Output

```
compose(outputs: list[tuple[Region, RegionOutput]]) -> SVGDocument
write_svg(doc: SVGDocument, path: Path) -> None
write_png(doc: SVGDocument, path: Path, dpi: int) -> None
```

### RegionContext (v2)

```
region:  (left, bottom, right, top)  -- master canvas coordinates
palette: dict[str, str]              -- name -> hex
surface: VectorSurface | RasterSurface
layout:  LayoutGuide                 -- sub-zones within region
```

### VectorSurface

```
group: drawsvg.Group   -- append elements here
```

### RasterSurface

```
fig:  matplotlib.figure.Figure
ax:   matplotlib.axes.Axes   -- draw here
```

---

## Data Flow (v2)

```
Specification file
      |
      v
  [Parser]  -- validates types, colour names (unchanged)
      |
      v
  [Layout Engine]
      |
      +-- compute region for element 1
      |       |
      |       v
      |   [Element 1 renderer]  (drawsvg backend)
      |       |
      |       v
      |   VectorOutput (drawsvg group)
      |
      +-- compute region for element 2
      |       |
      |       v
      |   [Element 2 renderer]  (matplotlib backend -- chart)
      |       |
      |       v
      |   RasterOutput (PNG bytes)
      |
      +-- compute region for element N  ...
      |
      v
  [Compositor]
      -- inserts VectorOutputs as SVG <g> elements
      -- inserts RasterOutputs as SVG <image> elements
      |
      v
  [Output Writer]
      -- SVG direct write
      -- PNG via cairosvg
```

---

## Constraints and Non-Negotiable Decisions

### D-01 -- Palette is closed at build time (carries forward unchanged)

### D-02 -- Canvas code does not control figure or document lifecycle

Canvas code in raster mode: must not call `plt.savefig`, `plt.close`, `plt.figure`, `plt.show`.
Canvas code in vector mode: must not modify the master SVG document, append to anything outside
its injected group, or call drawsvg file-write functions.

Rationale: The layout engine owns the master document. Canvas code is a guest in its region.

### D-03 -- Validation is total before rendering begins (carries forward unchanged)

### D-04 -- Element order is the layout order (carries forward unchanged)

### D-05 -- The specification format is YAML (carries forward unchanged)

### D-06 -- Raster regions are composited, not co-rendered

A matplotlib chart rendered into a region is embedded as a PNG inside the SVG. It does not
share a figure with other elements. Each raster region is an isolated render. This preserves
the "elements do not share state" guarantee from v1.

Rationale: If two elements shared a matplotlib figure, one element's render could corrupt the
other's output. Isolation is the only safe design.

### D-07 -- The master canvas is SVG

The layout engine always produces SVG as its internal representation. PNG is a derived format,
always produced by converting the SVG. This means the SVG is always the source of truth, and
PNG quality is a function of the conversion DPI, not of the layout engine.

Rationale: Vector output is lossless and infinitely scalable. Rasterisation is a one-way
transform and should be the last step, not an intermediate one.

### D-08 -- Backend selection is an implementation decision, not a specification decision

Specifications do not name backends. Element types have default backends; the canvas element
allows explicit selection. A future version may allow per-element backend hints, but this must
never be required for correct rendering.

Rationale: The specification describes what to show, not how to draw it. Backend selection is
an architectural concern.

---

## Backward Compatibility

v1 YAML specifications are valid v2 specifications without modification. The following hold:

- All element types from v1 exist in v2 with identical props schemas
- All palette names from v1 exist in v2 with identical hex values
- Canvas elements written for v1 (using `ax`) render correctly in v2 under `backend: raster`
- Output files are PNG by default, matching v1 behaviour

The only observable difference between v1 and v2 output is rendering quality: v2 produces
cleaner text, crisper shapes, and resolution-independent vector elements. The layout and
content are identical.

---

## What This Design Does NOT Specify

- Which version of drawsvg to use
- How the layout engine computes region sizes for each element type
- How SVG-to-PNG conversion is invoked (subprocess vs. Python API)
- The exact set of element types beyond those in v1
- Testing strategy
- How the backend selection mechanism is wired in the registry