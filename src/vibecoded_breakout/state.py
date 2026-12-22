from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GameState:
    """La posición de la pala recorre el intervalo disponible de 0 a 1."""

    paddle_position: float = 0.5
    running: bool = True
