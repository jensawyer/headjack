from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from headjack.domain.facet import Facet
from headjack.infrastructure.frontmatter_loader import load_facet


def local_roots(base: Path | None = None) -> dict[str, Path]:
    base = base or Path.cwd()
    root = base / ".headjack"
    return {
        "root": root,
        "facets": root / "facets",
        "blueprints": root / "blueprints",
        "locks": root / "locks",
    }


def iter_local(kind: str, base: Path | None = None) -> Iterator[Path]:
    roots = local_roots(base)
    folder = roots[kind]
    if folder.exists():
        for p in folder.iterdir():
            if p.is_file():
                yield p


def load_local_facets(base: Path | None = None) -> list[Facet]:
    return [load_facet(p) for p in iter_local("facets", base)]
