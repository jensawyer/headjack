from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from headjack.cli.main import app


def test_create_facet(tmp_path: Path) -> None:
    runner = CliRunner()
    out_dir = tmp_path / ".headjack" / "programs"
    result = runner.invoke(
        app,
        ["create-program", "glossary-acme", "--title", "Acme Glossary", "--out-dir", str(out_dir)],
    )
    assert result.exit_code == 0
    facet_path = out_dir / "glossary-acme.md"
    assert facet_path.exists()
    content = facet_path.read_text(encoding="utf-8")
    assert "id: glossary-acme" in content
    assert "title: Acme Glossary" in content


def test_import_facet_without_frontmatter(tmp_path: Path) -> None:
    runner = CliRunner()
    src = tmp_path / "gloss.md"
    src.write_text("# Glossary\n\nTerm: Value\n", encoding="utf-8")
    out_dir = tmp_path / ".headjack" / "programs"
    result = runner.invoke(
        app, ["import-program", str(src), "--id", "glossary-imported", "--out-dir", str(out_dir)]
    )
    assert result.exit_code == 0
    facet_path = out_dir / "glossary-imported.md"
    assert facet_path.exists()
    content = facet_path.read_text(encoding="utf-8")
    assert "id: glossary-imported" in content
    assert "# Glossary" in content
