from __future__ import annotations

from typer.testing import CliRunner

from headjack.cli.main import app


def test_list_shows_builtins() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert "Built-in programs:" in result.stdout
    assert "base-python.md" in result.stdout
    assert "skill-fastapi-core.md" in result.stdout
    assert "Built-in loadouts:" in result.stdout
    assert "python-fastapi-core.yaml" in result.stdout
