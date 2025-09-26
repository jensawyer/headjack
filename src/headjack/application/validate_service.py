from __future__ import annotations

from headjack.domain.program import Program


class ValidateService:
    def validate_requires_conflicts(self, programs: list[Program]) -> None:
        ids: set[str] = {f.id for f in programs}

        # requires: allow either program id or provided capability
        provides: set[str] = (
            set().union(*[set(f.provides) for f in programs]) if programs else set()
        )

        for f in programs:
            for req in f.requires:
                if (req not in ids) and (req not in provides):
                    raise ValueError(f"Program {f.id} requires '{req}' not present")

        # conflicts: conflict if any match by id or tag
        for i, a in enumerate(programs):
            for b in programs[i + 1 :]:
                if (a.id in b.conflicts) or (b.id in a.conflicts):
                    raise ValueError(f"Conflict between {a.id} and {b.id}")
                if set(a.tags) & set(b.conflicts) or set(b.tags) & set(a.conflicts):
                    raise ValueError(f"Tag-based conflict between {a.id} and {b.id}")
