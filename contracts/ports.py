"""Interfaces que la aplicación usa para comunicarse con sus adaptadores."""

from typing import Protocol, TypeVar

from .actions import InputAction
from .levels import LevelDefinition
from .screens import ScreenSnapshot
from .simulation import SimulationEvent


WorldView = TypeVar("WorldView", contravariant=True)
DomainEvent = TypeVar("DomainEvent", contravariant=True)
LevelData = TypeVar("LevelData", covariant=True)


class InputSource(Protocol):
    def poll(self) -> tuple[InputAction, ...]:
        """Devuelve las acciones pendientes en orden y consume el lote."""


class Presenter(Protocol[WorldView]):
    def render(self, screen: ScreenSnapshot[WorldView]) -> None:
        """Presenta una instantánea completa."""


class AudioOutput(Protocol[DomainEvent]):
    def play(self, events: tuple[SimulationEvent[DomainEvent], ...]) -> None:
        """Traduce los eventos de simulación a efectos de audio."""


class LevelRepository(Protocol[LevelData]):
    def load_catalog(self) -> tuple[LevelDefinition[LevelData], ...]:
        """Devuelve el catálogo validado en orden de juego."""
