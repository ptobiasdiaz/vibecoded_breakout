"""Instantáneas de solo lectura para los adaptadores de presentación."""

from dataclasses import dataclass
from typing import Generic, TypeVar

from .simulation import LevelOutcome


WorldView = TypeVar("WorldView", covariant=True)


@dataclass(frozen=True)
class LevelSummary:
    id: str
    title: str


@dataclass(frozen=True)
class MenuScreen:
    levels: tuple[LevelSummary, ...]


@dataclass(frozen=True)
class GameScreen(Generic[WorldView]):
    level: LevelSummary
    tick: int
    world: WorldView


@dataclass(frozen=True)
class PausedScreen(Generic[WorldView]):
    game: GameScreen[WorldView]


@dataclass(frozen=True)
class ResultScreen(Generic[WorldView]):
    game: GameScreen[WorldView]
    outcome: LevelOutcome


ScreenSnapshot = MenuScreen | GameScreen[WorldView] | PausedScreen[WorldView] | ResultScreen[WorldView]
