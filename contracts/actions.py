"""Acciones lógicas emitidas por los adaptadores de entrada."""

from dataclasses import dataclass
from enum import Enum


class GlobalAction(Enum):
    QUIT = "quit"
    OPEN_MENU = "open_menu"
    PAUSE = "pause"
    RESUME = "resume"
    RESTART_LEVEL = "restart_level"


@dataclass(frozen=True)
class SelectLevel:
    level_id: str


class GameAction(Enum):
    MOVE_UP = "move_up"
    MOVE_DOWN = "move_down"
    MOVE_LEFT = "move_left"
    MOVE_RIGHT = "move_right"
    PRIMARY = "primary"


InputAction = GlobalAction | SelectLevel | GameAction
