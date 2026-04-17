"""
Exception hierarchy for diagram-dsl.
No dependencies on rendering libraries -- safe to import anywhere.
"""


class DiagramError(Exception):
    """Base class for all diagram-dsl errors."""


class UnknownColourError(DiagramError):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Unknown colour name: '{name}'. Use a name from the palette.")


class UnknownElementTypeError(DiagramError):
    def __init__(self, type_name: str) -> None:
        self.type_name = type_name
        super().__init__(f"Unknown element type: '{type_name}'. Check the element registry.")


class SpecValidationError(DiagramError):
    """Raised when a specification document fails structural validation."""


class ElementRenderError(DiagramError):
    def __init__(self, element_id: str, cause: Exception) -> None:
        self.element_id = element_id
        self.cause = cause
        super().__init__(f"Element '{element_id}' failed during rendering: {cause}")


class CanvasViolationError(DiagramError):
    """Raised when canvas code attempts a forbidden operation (e.g. plt.savefig)."""

    def __init__(self, operation: str) -> None:
        self.operation = operation
        super().__init__(
            f"Canvas code called forbidden operation: '{operation}'. "
            "Canvas code must not control figure lifecycle (savefig, close, figure)."
        )