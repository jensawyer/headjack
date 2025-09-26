from __future__ import annotations

import importlib.resources as ir
from collections.abc import Iterator
from dataclasses import dataclass
from importlib.resources.abc import Traversable

from headjack.domain.program import Program
from headjack.infrastructure.frontmatter_loader import load_program_text

CATALOG_PKG = "headjack.catalog"


@dataclass(frozen=True)
class BuiltinItem:
    path: Traversable
    kind: str  # "program" or "loadout"


def builtin_roots() -> dict[str, Traversable]:
    files = ir.files(CATALOG_PKG)
    programs = files.joinpath("programs")
    loadouts = files.joinpath("loadouts")
    return {"programs": programs, "loadouts": loadouts}


def iter_builtin(kind: str) -> Iterator[Traversable]:
    roots = builtin_roots()
    root = roots[kind]
    if root.is_dir():
        for p in root.iterdir():
            if p.is_file():
                yield p


def load_builtin_programs() -> list[Program]:
    items: list[Program] = []
    for p in iter_builtin("programs"):
        try:
            text = p.read_text(encoding="utf-8")
            items.append(load_program_text(text))
        except Exception:
            continue
    return items
