from __future__ import annotations

from pydantic import BaseModel


class LockedFacet(BaseModel):
    id: str
    version: str
    checksum: str | None = None
    source: str  # builtin|local|plugin:<name>


class BlueprintLock(BaseModel):
    blueprint_id: str
    blueprint_version: str
    facets: list[LockedFacet]
