from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from headjack.cli.main import app


def test_build_with_debug_markers_inserts_comments(tmp_path: Path) -> None:
    runner = CliRunner()
    out_dir = tmp_path
    result = runner.invoke(
        app,
        [
            "build",
            "python-fastapi-core",
            "--debug-markers",
            "--no-emit-trace",
            "-o",
            "AGENTS.md",
            "--out-dir",
            str(out_dir),
        ],
    )
    assert result.exit_code == 0, result.stdout
    out_path = out_dir / "AGENTS.md"
    content = out_path.read_text(encoding="utf-8")
    assert "<!-- Program: base-python@1.0.0 -->" in content
    assert "<!-- Program: skill-fastapi-core@1.0.0 -->" in content
