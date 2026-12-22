from collections.abc import Callable
from contextlib import ExitStack
from time import monotonic

from .ports import Input, Renderer
from .state import GameState
from .update import update


def run(
    controls: Input,
    renderer: Renderer,
    *,
    clock: Callable[[], float] = monotonic,
    state: GameState = GameState(),
) -> GameState:
    """Ejecuta el juego y cierra ambos adaptadores incluso si hay un error."""
    with ExitStack() as stack:
        stack.callback(controls.close)
        stack.callback(renderer.close)
        previous = clock()
        while state.running:
            actions = controls.poll()
            now = clock()
            state = update(state, actions, now - previous)
            previous = now
            if state.running:
                renderer.render(state)
        return state
