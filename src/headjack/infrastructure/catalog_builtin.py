from __future__ import annotations

import importlib.resources as ir
from collections.abc import Iterator
from dataclasses import dataclass
from importlib.resources.abc import Traversable

from headjack.domain.facet import Facet
from headjack.infrastructure.frontmatter_loader import load_facet_text

CATALOG_PKG = "headjack.catalog"


@dataclass(frozen=True)
class BuiltinItem:
    path: Traversable
    kind: str  # "facet" or "blueprint"


def builtin_roots() -> dict[str, Traversable]:
    files = ir.files(CATALOG_PKG)
    facets = files.joinpath("facets")
    blueprints = files.joinpath("blueprints")
    return {"facets": facets, "blueprints": blueprints}


def iter_builtin(kind: str) -> Iterator[Traversable]:
    roots = builtin_roots()
    root = roots[kind]
    if root.is_dir():
        for p in root.iterdir():
            if p.is_file():
                yield p


def load_builtin_facets() -> list[Facet]:
    items: list[Facet] = []
    for p in iter_builtin("facets"):
        try:
            text = p.read_text(encoding="utf-8")
            items.append(load_facet_text(text))
        except Exception:
            continue
    return items
