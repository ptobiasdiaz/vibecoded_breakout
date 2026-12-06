"""Eventos de dominio emitidos por la simulación."""

from dataclasses import dataclass
from enum import Enum
from typing import Generic, TypeVar


DomainEvent = TypeVar("DomainEvent", covariant=True)


class LevelOutcome(Enum):
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class LevelStarted:
    level_id: str


@dataclass(frozen=True)
class LevelFinished:
    level_id: str
    outcome: LevelOutcome


@dataclass(frozen=True)
class GameplayEvent(Generic[DomainEvent]):
    detail: DomainEvent


SimulationEvent = LevelStarted | LevelFinished | GameplayEvent[DomainEvent]
