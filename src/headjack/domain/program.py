from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ProgramInput(BaseModel):
    type: str = Field(description="Type hint for the variable (string, number, etc.)")
    required: bool = False
    default: Any | None = None
    description: str | None = None


class Program(BaseModel):
    id: str
    version: str
    title: str
    description: str | None = None
    tags: list[str] = Field(default_factory=list)
    provides: list[str] = Field(default_factory=list)
    requires: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)
    inputs: dict[str, ProgramInput] = Field(default_factory=dict)
    license: str | None = None
    checksum: str | None = None

    # Raw body content of the program markdown
    body: str = Field(default="")
