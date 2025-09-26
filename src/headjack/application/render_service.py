from __future__ import annotations

from headjack.application.compose_service import ComposeService
from headjack.domain.loadout import Loadout
from headjack.domain.program import Program


class RenderService:
    def __init__(self) -> None:
        self._composer = ComposeService()

    def render(
        self,
        lo: Loadout,
        programs: list[Program],
        *,
        include_header: bool = True,  # ignored; kept for API compatibility
        include_markers: bool = False,
    ) -> str:
        # Intentionally do not include any header/comments. Metadata lives in sidecar.
        return self._composer.compose(programs, include_markers=include_markers)
