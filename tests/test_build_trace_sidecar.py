from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from headjack.cli.main import app


def test_build_writes_trace_sidecar_by_default(tmp_path: Path) -> None:
    runner = CliRunner()
    out_dir = tmp_path
    result = runner.invoke(
        app,
        [
            "build",
            "python-fastapi-core",
            "-o",
            "AGENTS.md",
            "--out-dir",
            str(out_dir),
        ],
    )
    assert result.exit_code == 0, result.stdout
    out_path = out_dir / "AGENTS.md"
    assert out_path.exists()
    # Default format is JSON; ensure sidecar exists (content has timestamp; don't assert contents)
    trace_path = out_dir / "AGENTS.md-headjack-trace.json"
    assert trace_path.exists()
