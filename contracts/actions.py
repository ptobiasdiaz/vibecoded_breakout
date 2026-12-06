"""Acciones lógicas emitidas por los adaptadores de entrada."""

from dataclasses import dataclass
from enum import Enum


class GlobalAction(Enum):
    QUIT = "quit"
    OPEN_MENU = "open_menu"
    PAUSE = "pause"
    RESUME = "resume"
    RESTART_LEVEL = "restart_level"
    START_GAME = "start_game"
    OPEN_SCORES = "open_scores"
    OPEN_OPTIONS = "open_options"
    CONTINUE = "continue"
    TOGGLE_MUSIC = "toggle_music"
    TOGGLE_EFFECTS = "toggle_effects"


@dataclass(frozen=True)
class SelectLevel:
    level_id: str


class GameAction(Enum):
    MOVE_UP = "move_up"
    MOVE_DOWN = "move_down"
    MOVE_LEFT = "move_left"
    MOVE_RIGHT = "move_right"
    PRIMARY = "primary"


@dataclass(frozen=True)
class MovePaddle:
    """Posición horizontal solicitada, entre 0 (izquierda) y 1 (derecha)."""

    x: float


@dataclass(frozen=True)
class EnterInitialsText:
    text: str


class InitialsAction(Enum):
    BACKSPACE = "backspace"
    SUBMIT = "submit"


InputAction = GlobalAction | SelectLevel | GameAction | MovePaddle | EnterInitialsText | InitialsAction
