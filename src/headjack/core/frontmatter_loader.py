from __future__ import annotations

from pathlib import Path
from typing import Any

import frontmatter
from pydantic import ValidationError

from headjack.domain.program import Program


def load_program(path: Path) -> Program:
    post = frontmatter.load(path)
    meta = dict(post.metadata or {})
    body: str = post.content or ""
    try:
        return Program(**meta, body=body)
    except ValidationError as e:
        raise ValueError(f"Invalid program {path}: {e}") from e


def parse_frontmatter_only(path: Path) -> tuple[dict[str, Any], str]:
    post = frontmatter.load(path)
    meta = dict(post.metadata or {})
    body: str = post.content or ""
    return meta, body


def load_program_text(text: str) -> Program:
    post = frontmatter.loads(text)
    meta = dict(post.metadata or {})
    body: str = post.content or ""
    try:
        return Program(**meta, body=body)
    except ValidationError as e:
        raise ValueError(f"Invalid program from text: {e}") from e
