from __future__ import annotations

from headjack.domain.facet import Facet


class ValidateService:
    def validate_requires_conflicts(self, facets: list[Facet]) -> None:
        ids: set[str] = {f.id for f in facets}

        # requires: allow either facet id or provided capability
        provides: set[str] = set().union(*[set(f.provides) for f in facets]) if facets else set()

        for f in facets:
            for req in f.requires:
                if (req not in ids) and (req not in provides):
                    raise ValueError(f"Facet {f.id} requires '{req}' not present")

        # conflicts: conflict if any match by id or tag
        for i, a in enumerate(facets):
            for b in facets[i + 1 :]:
                if (a.id in b.conflicts) or (b.id in a.conflicts):
                    raise ValueError(f"Conflict between {a.id} and {b.id}")
                if set(a.tags) & set(b.conflicts) or set(b.tags) & set(a.conflicts):
                    raise ValueError(f"Tag-based conflict between {a.id} and {b.id}")
