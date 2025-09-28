from __future__ import annotations

from importlib.resources.abc import Traversable
from pathlib import Path

from headjack.domain.loadout import Loadout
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

        # conflicts: conflict if any match by id or provided capability (not tags)
        for i, a in enumerate(programs):
            for b in programs[i + 1 :]:
                if (a.id in b.conflicts) or (b.id in a.conflicts):
                    raise ValueError(f"Conflict between {a.id} and {b.id}")
                # capability conflicts
                if set(a.provides) & set(b.conflicts):
                    raise ValueError(
                        f"Conflict: {b.id} conflicts with capability provided by {a.id}"
                    )
                if set(b.provides) & set(a.conflicts):
                    raise ValueError(
                        f"Conflict: {a.id} conflicts with capability provided by {b.id}"
                    )

    def validate_loadout_programs_exist(
        self,
        loadout: Loadout,
        *,
        local_programs_dir: Path,
        builtin_programs_dir: Traversable,
    ) -> None:
        """Ensure all program selectors in a loadout can be resolved by id.

        Resolution logic mirrors the build command: prefer local `.headjack/programs/<id>.md`,
        then fall back to built-in packaged programs.
        """
        missing: list[str] = []
        for sel in loadout.programs:
            facet_id, _, _version = sel.partition("@")
            local_path: Path = local_programs_dir / f"{facet_id}.md"
            if local_path.exists():
                continue
            builtin_path = builtin_programs_dir.joinpath(f"{facet_id}.md")
            if getattr(builtin_path, "is_file", lambda: False)():
                continue
            missing.append(sel)

        if missing:
            raise ValueError("Missing programs referenced by loadout: " + ", ".join(missing))
