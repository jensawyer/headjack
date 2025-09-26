from __future__ import annotations

from pathlib import Path

from headjack.infrastructure.frontmatter_loader import load_program


def test_load_program_from_markdown(tmp_path: Path) -> None:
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
    program = load_program(p)
    assert program.id == "sample"
    assert program.version == "0.0.1"
    assert "Hello" in program.body
