from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class LoadoutOutput(BaseModel):
    filename: str = Field(default="AGENTS.md")
    include_metadata: bool = Field(default=True)


class Loadout(BaseModel):
    id: str
    version: str
    title: str
    output: LoadoutOutput = Field(default_factory=LoadoutOutput)
    programs: list[str] = Field(description="Ordered program selectors, prefer pinned 'id@version'")
    variables: dict[str, Any] = Field(default_factory=dict)
    rules: dict[str, Any] = Field(default_factory=dict)
