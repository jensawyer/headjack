from __future__ import annotations

from pathlib import Path

import yaml
from typer.testing import CliRunner

from headjack.cli.main import app


def test_validate_fails_when_program_missing(tmp_path: Path) -> None:
    runner = CliRunner()

    # Create local loadout that references a missing program id
    headjack_dir = tmp_path / ".headjack"
    (headjack_dir / "loadouts").mkdir(parents=True)
    bad = {
        "id": "bad-loadout",
        "version": "0.0.1",
        "title": "Bad",
        "output": {"filename": "AGENTS.md", "include_metadata": False},
        "programs": ["nonexistent-prog@1.0.0"],
        "variables": {},
        "rules": {},
    }
    lo_path = headjack_dir / "loadouts" / "bad-loadout.yaml"
    lo_path.write_text(yaml.safe_dump(bad), encoding="utf-8")

    # Validate by path should fail with missing program message
    result = runner.invoke(app, ["validate", str(lo_path)])
    assert result.exit_code != 0
    assert result.exception is not None
    assert "Missing programs referenced by loadout" in str(result.exception)
