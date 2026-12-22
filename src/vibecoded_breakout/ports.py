from collections.abc import Set
from typing import Protocol

from .actions import Action
from .state import GameState


class Input(Protocol):
    def poll(self) -> Set[Action]:
        """Devuelve las acciones activas en este fotograma."""
        ...

    def close(self) -> None: ...


class Renderer(Protocol):
    def render(self, state: GameState) -> None: ...

    def close(self) -> None: ...
