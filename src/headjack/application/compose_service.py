from __future__ import annotations

from headjack.domain.program import Program


class ComposeService:
    def compose(self, programs: list[Program]) -> str:
        # Simple deterministic composition: join with separators
        parts: list[str] = []
        for pr in programs:
            parts.append(f"\n<!-- Program: {pr.id}@{pr.version} -->\n")
            parts.append(pr.body.rstrip() + "\n")
        return "\n".join(parts).lstrip() + "\n"
