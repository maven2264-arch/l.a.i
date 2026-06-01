"""Common interface helpers for game adapters."""

from __future__ import annotations


class GameInterface:
    """Documented adapter surface for supported games."""

    def read_state(self) -> dict[str, object]:
        raise NotImplementedError

    def apply_action(self, action: dict[str, object], result: dict[str, object]) -> dict[str, object]:
        raise NotImplementedError
