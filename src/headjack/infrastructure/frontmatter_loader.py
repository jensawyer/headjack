from __future__ import annotations

from pathlib import Path
from typing import Any

import frontmatter
from pydantic import ValidationError

from headjack.domain.facet import Facet


def load_facet(path: Path) -> Facet:
    post = frontmatter.load(path)
    meta = dict(post.metadata or {})
    body: str = post.content or ""
    try:
        return Facet(**meta, body=body)
    except ValidationError as e:
        raise ValueError(f"Invalid facet {path}: {e}") from e


def parse_frontmatter_only(path: Path) -> tuple[dict[str, Any], str]:
    post = frontmatter.load(path)
    meta = dict(post.metadata or {})
    body: str = post.content or ""
    return meta, body


def load_facet_text(text: str) -> Facet:
    post = frontmatter.loads(text)
    meta = dict(post.metadata or {})
    body: str = post.content or ""
    try:
        return Facet(**meta, body=body)
    except ValidationError as e:
        raise ValueError(f"Invalid facet from text: {e}") from e
