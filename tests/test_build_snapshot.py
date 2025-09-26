from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from headjack.cli.main import app


def test_build_python_fastapi_no_header_snapshot(tmp_path: Path, snapshot: str) -> None:
    runner = CliRunner()
    out_dir = tmp_path
    result = runner.invoke(
        app,
        [
            "build",
            "python-fastapi-core",
            "--no-header",
            "--no-emit-trace",
            "-o",
            "AGENTS.md",
            "--out-dir",
            str(out_dir),
        ],
    )
    assert result.exit_code == 0, result.stdout
    out_path = out_dir / "AGENTS.md"
    assert out_path.exists()
    content = out_path.read_text(encoding="utf-8")
    assert content == snapshot


def test_build_python_fastapi_with_header_snapshot(tmp_path: Path, snapshot: str) -> None:
    runner = CliRunner()
    out_dir = tmp_path
    result = runner.invoke(
        app,
        [
            "build",
            "python-fastapi-core",
            "--no-emit-trace",
            "-o",
            "AGENTS.md",
            "--out-dir",
            str(out_dir),
        ],
    )
    assert result.exit_code == 0, result.stdout
    out_path = out_dir / "AGENTS.md"
    assert out_path.exists()
    content = out_path.read_text(encoding="utf-8")
    assert content == snapshot
