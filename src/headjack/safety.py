from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

_VAR_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def safe_substitute(text: str, variables: dict[str, str], *, allow_unknown: bool = False) -> str:
    """Substitute ${var} placeholders with provided variables.

    - Only exact ${var} tokens are replaced.
    - Unknown variables raise unless allow_unknown=True (then left intact).
    """

    def repl(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in variables:
            return str(variables[key])
        if allow_unknown:
            return match.group(0)
        raise KeyError(f"Unknown variable: {key}")

    return _VAR_PATTERN.sub(repl, text)


def verify_checksum(body: str, expected_hex: str) -> None:
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    if digest != expected_hex:
        raise ValueError("Checksum mismatch for program body")


def ensure_within_roots(path: Path, roots: list[Path]) -> Path:
    path = path.resolve()
    for root in roots:
        root_r = root.resolve()
        try:
            path.relative_to(root_r)
            return path
        except ValueError:
            continue
    raise PermissionError(f"Path {path} is outside allowed roots")


def sanitize_filename(name: str) -> str:
    # Remove control chars and path separators
    name = re.sub(r"[\r\n\t]", " ", name)
    name = name.replace(os.sep, "-").replace("/", "-")
    name = re.sub(r"[^A-Za-z0-9._\- ]+", "", name)
    name = name.strip()
    return name or "AGENTS.md"
