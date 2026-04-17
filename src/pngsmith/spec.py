"""
Pydantic models for diagram specification documents.

A spec document is a YAML file parsed by yaml.safe_load and validated here.
Colour name resolution is a separate second pass performed by the renderer,
so that error messages can name the element and the bad value together.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, model_validator


class ElementSpec(BaseModel):
    """A single element in a diagram specification.

    `type` and optional `id` are the only declared fields; all other keys
    are stored in model_extra and passed verbatim to the element renderer.
    """

    model_config = ConfigDict(extra="allow")

    type: str
    id: str = ""

    @property
    def props(self) -> dict:
        """All properties including extras, suitable for passing to a renderer."""
        return {**self.model_dump(exclude={"type", "id"}), **self.model_extra}


class DiagramSpec(BaseModel):
    """Top-level diagram specification."""

    model_config = ConfigDict(extra="forbid")

    title: str
    subtitle: str = ""
    output: str = ""
    width: float = 16.0
    height: float = 9.0
    elements: list[ElementSpec] = []

    @model_validator(mode="after")
    def at_least_one_element(self) -> DiagramSpec:
        if not self.elements:
            raise ValueError("A diagram specification must contain at least one element.")
        return self