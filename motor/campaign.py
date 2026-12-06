"""Simulación determinista de la campaña en pasos de tiempo fijos."""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from math import inf

from contracts.actions import GameAction, MovePaddle
from contracts.levels import LevelDefinition
from contracts.screens import GameScreen, LevelSummary, ResultScreen
from contracts.simulation import (
    GameplayEvent,
    LevelFinished,
    LevelOutcome,
    LevelStarted,
    SimulationEvent,
)


WIDTH = 320
HEIGHT = 240
BALL_RADIUS = 3
PADDLE_WIDTH = 52
PADDLE_Y = 218
PADDLE_STEP = 8
BRICK_POINTS = 100
INITIAL_LIVES = 3
EPSILON = 1e-9


@dataclass(frozen=True)
class Rect:
    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True)
class LevelData:
    bricks: tuple[Rect, ...]

    def __post_init__(self) -> None:
        if not self.bricks:
            raise ValueError("el nivel requiere al menos un ladrillo")


def decode_level_data(data: dict[str, object]) -> LevelData:
    """Decodifica rows, una cuadrícula de hasta 8 filas y 10 columnas.

    '#' representa un ladrillo y '.' una celda vacía.
    """
    rows = data.get("rows")
    if data.keys() != {"rows"} or not isinstance(rows, list) or not 1 <= len(rows) <= 8:
        raise ValueError("se requiere un campo rows con entre 1 y 8 filas")
    if any(not isinstance(row, str) or not 1 <= len(row) <= 10
           or set(row) - {"#", "."} for row in rows):
        raise ValueError("cada fila requiere entre 1 y 10 caracteres '#' o '.'")
    if any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("todas las filas deben tener la misma longitud")
    left = (WIDTH - len(rows[0]) * 30) / 2
    return LevelData(tuple(
        Rect(left + column * 30 + 1, 24 + index * 14, 28, 12)
        for index, row in enumerate(rows)
        for column, cell in enumerate(row)
        if cell == "#"
    ))


@dataclass(frozen=True)
class Ball:
    x: float
    y: float
    vx: float
    vy: float
    radius: int = BALL_RADIUS


@dataclass(frozen=True)
class WorldView:
    width: int
    height: int
    paddle: Rect
    ball: Ball
    bricks: tuple[Rect, ...]
    score: int
    lives: int


@dataclass(frozen=True)
class BrickDestroyed:
    brick: Rect
    points: int


@dataclass(frozen=True)
class LifeLost:
    lives: int


Event = SimulationEvent[BrickDestroyed | LifeLost]


@dataclass(frozen=True)
class _Hit:
    time: float
    reflect_x: bool = False
    reflect_y: bool = False
    brick: Rect | None = None
    paddle: bool = False
    lost: bool = False


def _axis_times(position: float, velocity: float, low: float, high: float) -> tuple[float, float]:
    if velocity == 0:
        return (-inf, inf) if low <= position <= high else (inf, -inf)
    first, second = (low - position) / velocity, (high - position) / velocity
    return min(first, second), max(first, second)


def _box_hit(ball: Ball, box: Rect) -> _Hit | None:
    radius = ball.radius
    enter_x, exit_x = _axis_times(ball.x, ball.vx, box.x - radius, box.x + box.width + radius)
    enter_y, exit_y = _axis_times(ball.y, ball.vy, box.y - radius, box.y + box.height + radius)
    entry = max(enter_x, enter_y)
    if entry < -EPSILON or entry > min(exit_x, exit_y):
        return None
    return _Hit(max(0.0, entry), enter_x >= entry - EPSILON, enter_y >= entry - EPSILON)


class Campaign:
    """Consume acciones por tick y publica eventos en el orden de emisión.

    start reinicia la campaña desde el primer nivel. PRIMARY lanza la bola
    desde la pala. snapshot conserva la última vista al concluir la campaña.
    """

    def __init__(self, levels: Iterable[LevelDefinition[LevelData]]) -> None:
        self._levels = tuple(levels)
        if not self._levels:
            raise ValueError("la campaña requiere al menos un nivel")
        self.start()

    def start(self) -> tuple[Event, ...]:
        self._index = 0
        self._score = 0
        self._lives = INITIAL_LIVES
        self._outcome: LevelOutcome | None = None
        return (self._start_level(),)

    def _start_level(self) -> LevelStarted:
        level = self._levels[self._index]
        self._tick = 0
        self._bricks = list(level.data.bricks)
        self._reset_serve()
        return LevelStarted(level.id)

    def _reset_serve(self) -> None:
        self._paddle = Rect((WIDTH - PADDLE_WIDTH) / 2, PADDLE_Y, PADDLE_WIDTH, 8)
        self._ball = Ball(WIDTH / 2, PADDLE_Y - BALL_RADIUS, 0, 0)

    def snapshot(self) -> GameScreen[WorldView] | ResultScreen[WorldView]:
        level = self._levels[self._index]
        world = WorldView(
            WIDTH, HEIGHT, self._paddle, self._ball, tuple(self._bricks), self._score, self._lives
        )
        game = GameScreen(LevelSummary(level.id, level.title), self._tick, world)
        if self._outcome is not None:
            return ResultScreen(game, self._outcome)
        return game

    def step(self, actions: Iterable[GameAction | MovePaddle] = ()) -> tuple[Event, ...]:
        if self._outcome is not None:
            return ()
        self._tick += 1
        for action in actions:
            if action in (GameAction.MOVE_LEFT, GameAction.MOVE_RIGHT):
                delta = -PADDLE_STEP if action is GameAction.MOVE_LEFT else PADDLE_STEP
                self._move_paddle(self._paddle.x + delta)
            elif isinstance(action, MovePaddle):
                self._move_paddle(action.x * WIDTH - self._paddle.width / 2)
            elif action is GameAction.PRIMARY and self._ball.vy == 0:
                self._ball = replace(self._ball, vx=2, vy=-4)

        events: list[Event] = []
        if self._ball.vy != 0:
            self._move_ball(events)
        return tuple(events)

    def _move_paddle(self, left: float) -> None:
        x = max(0, min(WIDTH - self._paddle.width, left))
        self._paddle = replace(self._paddle, x=x)
        if self._ball.vy == 0:
            self._ball = replace(self._ball, x=x + self._paddle.width / 2)

    def _hits(self, ball: Ball) -> Iterable[_Hit]:
        if ball.vx < 0:
            yield _Hit((ball.radius - ball.x) / ball.vx, reflect_x=True)
        elif ball.vx > 0:
            yield _Hit((WIDTH - ball.radius - ball.x) / ball.vx, reflect_x=True)
        if ball.vy < 0:
            yield _Hit((ball.radius - ball.y) / ball.vy, reflect_y=True)
        else:
            yield _Hit((HEIGHT + ball.radius - ball.y) / ball.vy, lost=True)
            paddle_top = self._paddle.y - ball.radius
            # Solo cuenta la cara superior de la pala durante la caída.
            if ball.y <= paddle_top:
                time = (paddle_top - ball.y) / ball.vy
                x = ball.x + ball.vx * time
                if self._paddle.x - ball.radius <= x <= self._paddle.x + self._paddle.width + ball.radius:
                    yield _Hit(time, reflect_y=True, paddle=True)
        for brick in self._bricks:
            hit = _box_hit(ball, brick)
            if hit is not None:
                yield replace(hit, brick=brick)

    def _move_ball(self, events: list[Event]) -> None:
        remaining = 1.0
        while remaining > EPSILON:
            ball = self._ball
            hits = [hit for hit in self._hits(ball) if hit.time <= remaining]
            travel = min((hit.time for hit in hits), default=remaining)
            ball = replace(ball, x=ball.x + ball.vx * travel, y=ball.y + ball.vy * travel)
            self._ball = ball
            remaining -= travel
            contacts = [hit for hit in hits if hit.time <= travel + EPSILON]
            if any(hit.lost for hit in contacts):
                self._lose_life(events)
                return

            for hit in contacts:
                if hit.brick is not None:
                    self._bricks.remove(hit.brick)
                    self._score += BRICK_POINTS
                    events.append(GameplayEvent(BrickDestroyed(hit.brick, BRICK_POINTS)))
            if not self._bricks:
                self._finish_level(LevelOutcome.COMPLETED, events)
                return

            vx = ball.vx
            if any(hit.paddle for hit in contacts):
                offset = (ball.x - self._paddle.x) / self._paddle.width * 2 - 1
                vx = 3 * max(-1, min(1, offset))
            if any(hit.reflect_x for hit in contacts):
                vx = -vx
            vy = -ball.vy if any(hit.reflect_y for hit in contacts) else ball.vy
            self._ball = replace(ball, vx=vx, vy=vy)

    def _lose_life(self, events: list[Event]) -> None:
        self._lives -= 1
        events.append(GameplayEvent(LifeLost(self._lives)))
        if self._lives:
            self._reset_serve()
        else:
            self._finish_level(LevelOutcome.FAILED, events)

    def _finish_level(self, outcome: LevelOutcome, events: list[Event]) -> None:
        events.append(LevelFinished(self._levels[self._index].id, outcome))
        if outcome is LevelOutcome.COMPLETED and self._index + 1 < len(self._levels):
            self._index += 1
            events.append(self._start_level())
        else:
            self._outcome = outcome
