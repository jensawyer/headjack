from __future__ import annotations

from headjack.domain.facet import Facet


class ComposeService:
    def compose(self, facets: list[Facet]) -> str:
        # Simple deterministic composition: join with separators
        parts: list[str] = []
        for f in facets:
            parts.append(f"\n<!-- Facet: {f.id}@{f.version} -->\n")
            parts.append(f.body.rstrip() + "\n")
        return "\n".join(parts).lstrip() + "\n"
