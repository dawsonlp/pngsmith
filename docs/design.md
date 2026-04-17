# Diagram DSL -- Design Document

**Version**: 1.0
**Status**: Draft
**Author**: Architect

---

## Scope

This document defines the component boundaries, interfaces, and constraints for the Diagram DSL
system. It does not specify how the components are implemented.

---

## Components

### 1. Specification (the document)

A diagram specification is a plain-text document that describes a diagram's content and
structure. It is the sole input to the system. It contains:

- A diagram-level header (title, optional subtitle, optional output path)
- An ordered list of elements, each with a type and type-specific properties
- No coordinate values, no colour hex codes, no drawing commands

The specification format must be human-readable, diff-friendly, and unambiguous. It must be
legible to a person who has never seen the rendering library.

### 2. Palette

The palette is a closed, named set of colours. It is owned by the system, not by specifications
or element renderers. Every colour reference in a specification must resolve against the palette
at parse time. Unresolved names are a parse error, not a rendering error.

The palette is a domain object. It has no dependency on any drawing library.

### 3. Element

An element is a self-contained visual unit with a declared type, a set of typed properties, and
a rendering contract. Elements are the vocabulary of the specification language.

**Element contract:**
- An element receives a drawing context and its resolved properties
- It draws only within the region it is assigned
- It returns nothing and has no side effects other than drawing
- It does not read files, produce output, or depend on global state

Element types form a fixed registry. Unknown element types are a parse error.

### 4. Drawing Context

The drawing context is the interface between the renderer and elements. It carries:

- The active matplotlib axes
- The resolved palette (name -> colour value)
- The current coordinate space bounds (so elements know their available area)
- A layout guide (suggested zones for title, body, footer)

The drawing context is constructed once per render and passed to each element in sequence.
Elements must not store or share the context across element boundaries.

### 5. Canvas Element (escape hatch)

The canvas element is a special element type that designates a rectangular region for
arbitrary drawing code. It differs from other elements in that it accepts executable code
rather than declarative properties.

**Canvas element contract:**
- The code receives the drawing context (axes + palette + bounds)
- The code draws only within the declared region
- The code does not save files, create new figures, or modify figure-level properties
- An error in canvas code is caught, annotated with the element's identifier, and re-raised
  as a DiagramError -- the partial diagram is not saved

The canvas element resolves the tension between declarative simplicity and visual expressiveness
without weakening the guarantees of the declarative elements.

### 6. Renderer

The renderer is the orchestrator. It:

1. Reads a specification document
2. Parses and validates it, resolving all colour references against the palette
3. Constructs the figure and drawing context
4. Invokes each element's rendering function in declaration order
5. Saves the completed figure to the output path

The renderer has one decision boundary: it validates the specification before any drawing
begins. If validation fails, no figure is created and no partial output is written.

### 7. CLI

The CLI is thin infrastructure over the renderer. It accepts a specification file path and an
output file path, invokes the renderer, and reports success or failure. It has no logic of its
own.

---

## Interfaces

### Specification -> Palette (colour resolution)

```
resolve(name: str) -> colour_value
raises: UnknownColourError(name)
```

### Specification -> Element Registry (type resolution)

```
lookup(type_name: str) -> ElementRenderer
raises: UnknownElementTypeError(type_name)
```

### Renderer -> Element (rendering)

```
render(context: DrawingContext, props: ElementProps) -> None
raises: ElementRenderError(element_id, cause)
```

### CLI -> Renderer

```
render_file(spec_path: Path, output_path: Path) -> None
raises: DiagramError(message)
```

---

## Data Flows

```
Specification file
        |
        v
    [Parser]  <-- validates types and colour names
        |
        v
    [Renderer] -- constructs DrawingContext
        |
        v
    [Element 1]  draws to axes
    [Element 2]  draws to axes
    [Element N]  draws to axes (may be canvas element)
        |
        v
    [Save]  writes PNG to output path
```

---

## Constraints and Non-Negotiable Decisions

### D-01 -- Palette is closed at build time

New colours cannot be introduced at specification time. The palette is part of the system's
design. Adding a colour requires a code change and review, not a specification change.

Rationale: This is the only way to guarantee visual consistency across all diagrams. If the
specification can introduce hex codes, every diagram becomes a potential palette divergence.

### D-02 -- Canvas code does not control figure lifecycle

Canvas code receives an axes object. It cannot call `plt.savefig()`, `plt.close()`,
`plt.figure()`, or any other figure-lifecycle function. Violations are detected by inspecting
the call; violations that bypass detection corrupt the output silently and are the author's
responsibility.

Rationale: The renderer owns the figure. Canvas code is a guest.

### D-03 -- Validation is total before rendering begins

The renderer must validate the entire specification before invoking any element renderer. It
must not draw element 1, fail on element 2, and write a partial diagram.

Rationale: A partially-rendered PNG is worse than no file -- it can be mistaken for a correct
output.

### D-04 -- Element order is the layout order

Elements are drawn in declaration order. There is no z-index property, no named layer, and no
deferred placement. If element order matters (and it usually does), the author controls it by
ordering the element list.

Rationale: Simple mental model. The author sees the output sequence in the file sequence.

### D-05 -- The specification format is YAML

YAML is human-readable, supports multi-line strings naturally, and is already used in this
project for slide generation and configuration. No new format dependency is introduced.

---

## What This Design Does NOT Specify

- Which YAML parsing library to use
- How colours are represented internally
- How canvas code is executed (exec, importlib, subprocess)
- The exact set of element types beyond those required by FR-04
- Testing strategy
- File naming conventions

These are decisions for the technical design document.