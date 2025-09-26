from __future__ import annotations

from typer.testing import CliRunner

from headjack.cli.main import app


def test_list_shows_builtins() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert "Built-in facets:" in result.stdout
    assert "base-python.md" in result.stdout
    assert "Built-in blueprints:" in result.stdout
    assert "python-fastapi.yaml" in result.stdout
