from collections.abc import Set
from dataclasses import replace
from math import isfinite

from .actions import Action
from .state import GameState

PADDLE_SPEED = 1.0  # Recorridos completos por segundo.


def update(state: GameState, actions: Set[Action], seconds: float) -> GameState:
    if not isfinite(seconds) or seconds < 0:
        raise ValueError("El intervalo debe ser finito y no negativo")
    if not state.running or Action.QUIT in actions:
        return replace(state, running=False)

    direction = (Action.MOVE_RIGHT in actions) - (Action.MOVE_LEFT in actions)
    position = state.paddle_position + direction * PADDLE_SPEED * seconds
    return replace(state, paddle_position=max(0.0, min(position, 1.0)))
