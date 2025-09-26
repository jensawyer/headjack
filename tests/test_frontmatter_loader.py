from __future__ import annotations

from pathlib import Path

from headjack.infrastructure.frontmatter_loader import load_facet


def test_load_builtin_facet(tmp_path: Path) -> None:
    content = """---
id: sample
version: 0.0.1
title: Sample
tags: []
provides: []
requires: []
conflicts: []
license: MIT
inputs: {}
---

Hello
"""
    p = tmp_path / "sample.md"
    p.write_text(content, encoding="utf-8")
    facet = load_facet(p)
    assert facet.id == "sample"
    assert facet.version == "0.0.1"
    assert "Hello" in facet.body
