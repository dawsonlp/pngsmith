# Diagram DSL -- Requirements

**Version**: 1.0
**Status**: Draft
**Owner**: Highspring Engineering

---

## Problem Statement

Producing technical diagrams for client presentations currently requires writing 100-160 lines of
matplotlib Python per diagram. Each script repeats the same boilerplate (figure setup, colour
palette, title bar, footer, save path) and re-implements the same visual primitives (cards,
columns, flow arrows, badges) from scratch.

When an LLM is asked to produce a new diagram, it expends most of its reasoning budget on
coordinate arithmetic and matplotlib API calls rather than on diagram content. The resulting
scripts are fragile -- layout constants are scattered, palette values are duplicated, and small
changes (e.g. a colour shift) require editing every file.

---

## Stakeholders and Their Needs

| Stakeholder | Need |
|-------------|------|
| LLM (author) | Describe a diagram in plain, terse terms without specifying pixel coordinates or API calls |
| Human engineer | Trust that every diagram has a consistent look without reviewing boilerplate |
| Presentation owner | All diagrams share the same palette and chrome so the deck looks cohesive |
| Future maintainer | Change the palette or title style in one place and have it apply everywhere |

---

## Functional Requirements

### FR-01 -- Declarative diagram authoring

An author must be able to specify a complete diagram using a plain-text document format without
writing any drawing code. The document specifies what to draw, not how to draw it.

### FR-02 -- Named colour palette

All colour references must use human-readable names (e.g. `teal`, `navy`, `amber`). Hex codes
must not appear in diagram specifications.

### FR-03 -- Standard chrome

Every diagram must automatically receive a title bar (dark banner with title and optional
subtitle) and an optional footer (text line with a horizontal rule above it). These must not
require explicit coordinates from the author.

### FR-04 -- Composable layout elements

The system must support the visual primitives that appear across the existing diagram library:

- Multi-column layout with header bands and milestone cards
- Grid of status or information cards
- Linear flow chains with connecting arrows
- Timeline spine with phase dots
- Callout boxes (bordered note areas)
- Legend rows (coloured swatches with labels)
- Horizontal dividers

### FR-05 -- Raw canvas escape hatch

For diagrams that require custom visual logic beyond the standard primitives (e.g. radial
layouts, Gantt-style time axes, trigonometric positioning), the author must be able to designate
a bounded rectangular region and provide arbitrary drawing code that runs within that region.
The drawing code receives the active axes object and the named palette; it does not control
figure creation, DPI, or save path.

### FR-06 -- Consistent output

All diagrams must be saved as PNG at the same resolution, dimensions, and background colour
without the author specifying these parameters.

### FR-07 -- Single-command generation

A diagram must be producible by running one command with a specification file as input and an
output path as the target. No other arguments must be required.

### FR-08 -- Composable elements on one canvas

Multiple elements must be placeable on the same canvas, including a mix of declarative elements
and raw canvas regions.

---

## Non-Functional Requirements

### NFR-01 -- Author cognitive load

An LLM producing a diagram specification must not need to reason about coordinate systems,
DPI values, figure dimensions, or matplotlib internals. The specification language must be
learnable from examples without consulting library documentation.

### NFR-02 -- Palette consistency

It must be impossible to use a colour value that is not in the palette from a declarative
element specification. Unrecognised colour names must produce a clear error at parse time,
not at render time.

### NFR-03 -- Failure isolation

An error in a raw canvas escape hatch must produce a descriptive error message identifying
the problematic region without crashing silently or corrupting the output file.

### NFR-04 -- No hidden I/O in elements

Declarative element renderers must be pure functions. They must not write files, read external
data, or produce side effects other than drawing to the axes they are given.

---

## Constraints

### C-01 -- Existing diagram compatibility

The system must be able to represent every existing diagram in the library either as a
declarative specification or as a declarative frame with one or more raw canvas regions.
No existing diagram's visual output should require re-authoring from scratch.

### C-02 -- No new runtime dependencies for clients

Diagram specifications that use only declarative elements must render with the same
dependencies already present in the tooling environment (matplotlib, pyyaml). The raw
canvas escape hatch may use any library available in the environment.

### C-03 -- Python 3.13

The implementation must target Python 3.13 and use the tooling project's existing virtual
environment.

---

## Out of Scope

- Interactive or animated diagrams
- Web-based rendering
- Export to formats other than PNG
- Version-controlled diagram diffing
- Real-time preview or hot reload