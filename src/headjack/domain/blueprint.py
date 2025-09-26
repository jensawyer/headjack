from __future__ import annotations

from pydantic import BaseModel, Field


class BlueprintOutput(BaseModel):
    filename: str = Field(default="AGENTS.md")
    include_metadata: bool = Field(default=True)


class Blueprint(BaseModel):
    id: str
    version: str
    title: str
    output: BlueprintOutput = Field(default_factory=BlueprintOutput)
    facets: list[str] = Field(description="Ordered facet selectors, prefer pinned 'id@version'")
    variables: dict[str, str] = Field(default_factory=dict)
    rules: dict[str, str] = Field(default_factory=dict)
