from __future__ import annotations

from pydantic import BaseModel


class LockedProgram(BaseModel):
    id: str
    version: str
    checksum: str | None = None
    source: str  # builtin|local|plugin:<name>


class LoadoutLock(BaseModel):
    loadout_id: str
    loadout_version: str
    programs: list[LockedProgram]
