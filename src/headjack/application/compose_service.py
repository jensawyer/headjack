from __future__ import annotations

from headjack.domain.program import Program


class ComposeService:
    def compose(self, programs: list[Program], *, include_markers: bool = False) -> str:
        """Compose program bodies deterministically.

        - When include_markers is False (default), concatenate bodies only.
        - When include_markers is True, insert HTML comments marking program boundaries.
        """
        parts: list[str] = []
        for pr in programs:
            body = pr.body.strip()
            if include_markers:
                parts.append(f"<!-- Program: {pr.id}@{pr.version} -->\n\n{body}")
            else:
                parts.append(body)
        # Separate programs with a single blank line; end with newline for POSIX friendliness.
        return "\n\n".join(parts) + "\n"
