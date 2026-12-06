"""Presentación vectorial y traducción de eventos de pygame-ce."""

from dataclasses import dataclass
from typing import Callable, Generic, TypeVar

import pygame

from contracts.actions import (
    EnterInitialsText,
    GameAction,
    GlobalAction,
    InitialsAction,
    InputAction,
    MovePaddle,
)
from contracts.screens import (
    CreditsScreen,
    GameScreen,
    InitialsScreen,
    MenuScreen,
    OptionsScreen,
    PausedScreen,
    ResultScreen,
    ScoresScreen,
    ScreenSnapshot,
)
from contracts.simulation import LevelOutcome


World = TypeVar("World")
Rectangle = tuple[float, float, float, float]
SIZE = (800, 600)
COURT = pygame.Rect(48, 96, 704, 452)
BACKGROUND = (13, 19, 34)
PANEL = (25, 36, 57)
INK = (236, 243, 250)
MUTED = (167, 187, 211)
ACCENT = (112, 238, 210)

MOVEMENT = {
    pygame.K_LEFT: GameAction.MOVE_LEFT,
    pygame.K_a: GameAction.MOVE_LEFT,
    pygame.K_RIGHT: GameAction.MOVE_RIGHT,
    pygame.K_d: GameAction.MOVE_RIGHT,
    pygame.K_UP: GameAction.MOVE_UP,
    pygame.K_w: GameAction.MOVE_UP,
    pygame.K_DOWN: GameAction.MOVE_DOWN,
    pygame.K_s: GameAction.MOVE_DOWN,
}
CONFIRM = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


@dataclass(frozen=True)
class GameGeometry:
    """Geometría en coordenadas 0–1 del campo, con origen arriba a la izquierda.

    Los rectángulos usan x, y, ancho y alto. La pelota usa centro x, centro y
    y radio como fracción de la altura del campo.
    """

    paddle: Rectangle
    ball: tuple[float, float, float]
    bricks: tuple[Rectangle, ...] = ()
    score: int | None = None
    lives: int | None = None


@dataclass(frozen=True)
class Button:
    label: str
    action: InputAction
    rect: pygame.Rect


class PygameFrontend(Generic[World]):
    """Implementa Presenter e InputSource para la misma superficie.

    El arranque proporciona la superficie de destino y la proyección de la
    vista concreta de la simulación a GameGeometry. Debe inicializar vídeo
    antes de consultar la cola de eventos.
    """

    def __init__(
        self,
        surface: pygame.Surface,
        project_world: Callable[[World], GameGeometry],
    ) -> None:
        self.surface = surface
        self.project_world = project_world
        self.canvas = pygame.Surface(SIZE)
        pygame.font.init()
        self.title_font = pygame.font.Font(None, 68)
        self.body_font = pygame.font.Font(None, 32)
        self.screen: ScreenSnapshot[World] | None = None
        self.buttons: tuple[Button, ...] = ()
        self.focus = 0

    def _viewport(self) -> pygame.Rect:
        width, height = self.surface.get_size()
        scale = min(width / SIZE[0], height / SIZE[1])
        area = pygame.Rect(0, 0, max(1, round(SIZE[0] * scale)), max(1, round(SIZE[1] * scale)))
        area.center = self.surface.get_rect().center
        return area

    def _text(
        self, value: str, center: tuple[int, int], *, title: bool = False, color=INK
    ) -> None:
        font = self.title_font if title else self.body_font
        label = font.render(value, True, color)
        if label.get_width() > 704:
            height = max(1, round(label.get_height() * 704 / label.get_width()))
            label = pygame.transform.smoothscale(label, (704, height))
        self.canvas.blit(label, label.get_rect(center=center))

    def _choices(self, *choices: tuple[str, InputAction], top: int = 452) -> None:
        self.buttons = tuple(
            Button(label, action, pygame.Rect(224, top + 64 * index, 352, 52))
            for index, (label, action) in enumerate(choices)
        )

    def _court_rect(self, bounds: Rectangle) -> pygame.Rect:
        x, y, width, height = bounds
        return pygame.Rect(
            COURT.x + round(x * COURT.width),
            COURT.y + round(y * COURT.height),
            round(width * COURT.width),
            round(height * COURT.height),
        )

    def _game(self, screen: GameScreen[World]) -> None:
        self._text(screen.level.title, (400, 50))
        pygame.draw.rect(self.canvas, PANEL, COURT)
        geometry = self.project_world(screen.world)
        if geometry.score is not None:
            self._text(f"Puntos  {geometry.score}", (138, 50))
        if geometry.lives is not None:
            self._text(f"Vidas  {geometry.lives}", (662, 50))
        previous_clip = self.canvas.get_clip()
        self.canvas.set_clip(COURT)
        try:
            for brick in geometry.bricks:
                pygame.draw.rect(self.canvas, MUTED, self._court_rect(brick), border_radius=3)
            pygame.draw.rect(self.canvas, ACCENT, self._court_rect(geometry.paddle), border_radius=4)
            x, y, radius = geometry.ball
            center = (COURT.x + round(x * COURT.width), COURT.y + round(y * COURT.height))
            pygame.draw.circle(self.canvas, INK, center, max(1, round(radius * COURT.height)))
        finally:
            self.canvas.set_clip(previous_clip)
        pygame.draw.rect(self.canvas, MUTED, COURT, width=1)

    def _lines(self, lines: tuple[str, ...], *, color=MUTED) -> None:
        if not lines:
            return
        spacing = min(36, 252 / len(lines))
        font = self.body_font
        for index, line in enumerate(lines):
            label = font.render(line, True, color)
            scale = min(1, 704 / max(1, label.get_width()), spacing / label.get_height())
            if scale < 1:
                size = (max(1, int(label.get_width() * scale)), max(1, int(label.get_height() * scale)))
                label = pygame.transform.smoothscale(label, size)
            self.canvas.blit(label, label.get_rect(center=(400, round(171 + index * spacing))))

    def render(self, screen: ScreenSnapshot[World]) -> None:
        if type(screen) is not type(self.screen):
            self.focus = 0
            if isinstance(screen, InitialsScreen):
                pygame.key.start_text_input()
            elif isinstance(self.screen, InitialsScreen):
                pygame.key.stop_text_input()
        self.screen = screen
        self.buttons = ()
        self.canvas.fill(BACKGROUND)

        if isinstance(screen, MenuScreen):
            self._text("MENÚ", (400, 130), title=True)
            self._choices(
                ("JUGAR", GlobalAction.START_GAME),
                ("PUNTUACIONES", GlobalAction.OPEN_SCORES),
                ("OPCIONES", GlobalAction.OPEN_OPTIONS),
                ("SALIR", GlobalAction.QUIT),
                top=222,
            )
        elif isinstance(screen, GameScreen):
            self._game(screen)
        elif isinstance(screen, (PausedScreen, ResultScreen)):
            self._game(screen.game)
            pygame.draw.rect(self.canvas, BACKGROUND, (192, 174, 416, 330), border_radius=12)
            if isinstance(screen, PausedScreen):
                self._text("PAUSA", (400, 225), title=True)
                self._choices(("REANUDAR", GlobalAction.RESUME), ("MENÚ", GlobalAction.OPEN_MENU), top=300)
            else:
                heading = "CAMPAÑA COMPLETADA" if screen.outcome is LevelOutcome.COMPLETED else "FIN DE PARTIDA"
                self._text(heading, (400, 225))
                self._choices(("REINTENTAR", GlobalAction.RESTART_LEVEL), ("MENÚ", GlobalAction.OPEN_MENU), top=300)
        elif isinstance(screen, CreditsScreen):
            self._text("CRÉDITOS", (400, 94), title=True)
            self._lines(screen.lines)
            self._choices(("CONTINUAR", GlobalAction.CONTINUE))
        elif isinstance(screen, ScoresScreen):
            self._text("PUNTUACIONES", (400, 94), title=True)
            self._lines(tuple(
                f"{rank:>2}.   {entry.initials}   {entry.score}"
                for rank, entry in enumerate(screen.entries, start=1)
            ) or ("Sin puntuaciones",))
            self._choices(("VOLVER", GlobalAction.OPEN_MENU))
        elif isinstance(screen, OptionsScreen):
            self._text("OPCIONES", (400, 94), title=True)
            self._lines(screen.lines)
            self._choices(
                ("MÚSICA  " + ("SÍ" if screen.music else "NO"), GlobalAction.TOGGLE_MUSIC),
                ("EFECTOS  " + ("SÍ" if screen.effects else "NO"), GlobalAction.TOGGLE_EFFECTS),
                ("VOLVER", GlobalAction.OPEN_MENU),
                top=296,
            )
        elif isinstance(screen, InitialsScreen):
            self._text("INTRODUCE TUS INICIALES", (400, 94), title=True)
            self._text(f"Puntuación  {screen.score}", (400, 185), color=MUTED)
            pygame.draw.rect(self.canvas, PANEL, (224, 240, 352, 112), border_radius=8)
            self._text(screen.initials.ljust(3, "_"), (400, 296), title=True, color=ACCENT)
            if screen.message:
                self._text(screen.message, (400, 390), color=MUTED)
            self._choices(("GUARDAR", InitialsAction.SUBMIT))

        self._present()

    def _present(self) -> None:
        self._draw_buttons()
        viewport = self._viewport()
        self.surface.fill(BACKGROUND)
        frame = self.canvas
        if viewport.size != SIZE:
            frame = pygame.transform.smoothscale(frame, viewport.size)
        self.surface.blit(frame, viewport)
        if pygame.display.get_surface() is self.surface:
            pygame.display.flip()

    def _draw_buttons(self) -> None:
        for index, button in enumerate(self.buttons):
            focused = index == self.focus
            pygame.draw.rect(self.canvas, ACCENT if focused else PANEL, button.rect, border_radius=8)
            self._text(button.label, button.rect.center, color=BACKGROUND if focused else INK)

    def _key_action(self, key: int) -> InputAction | None:
        if isinstance(self.screen, InitialsScreen):
            if key == pygame.K_BACKSPACE:
                return InitialsAction.BACKSPACE
            if key == pygame.K_SPACE:
                return None
        if self.buttons:
            if key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s, pygame.K_TAB):
                if not isinstance(self.screen, InitialsScreen):
                    step = -1 if key in (pygame.K_UP, pygame.K_w) else 1
                    self.focus = (self.focus + step) % len(self.buttons)
            elif key in CONFIRM:
                return self.buttons[self.focus].action
        elif isinstance(self.screen, GameScreen):
            if key in CONFIRM:
                return GameAction.PRIMARY
            if key == pygame.K_p:
                return GlobalAction.PAUSE
            return MOVEMENT.get(key)
        return None

    def _mouse_action(self, event: pygame.event.Event) -> InputAction | None:
        viewport = self._viewport()
        if not viewport.collidepoint(event.pos):
            return None
        x = (event.pos[0] - viewport.x) * SIZE[0] / viewport.width
        y = (event.pos[1] - viewport.y) * SIZE[1] / viewport.height
        if self.buttons:
            for index, button in enumerate(self.buttons):
                if button.rect.collidepoint(int(x), int(y)):
                    self.focus = index
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        return button.action
                    break
        elif isinstance(self.screen, GameScreen):
            if event.type == pygame.MOUSEMOTION:
                return MovePaddle(max(0.0, min(1.0, (x - COURT.left) / COURT.width)))
            if COURT.collidepoint(int(x), int(y)):
                return GameAction.PRIMARY
        return None

    def poll(self) -> tuple[InputAction, ...]:
        actions: list[InputAction] = []
        previous_focus = self.focus
        for event in pygame.event.get():
            action = self._translate(event)
            if action is not None:
                actions.append(action)
        if self.focus != previous_focus:
            self._present()
        return tuple(actions)

    def _translate(self, event: pygame.event.Event) -> InputAction | None:
        if event.type == pygame.QUIT:
            return GlobalAction.QUIT
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return GlobalAction.QUIT
            return self._key_action(event.key)
        if event.type == pygame.TEXTINPUT and isinstance(self.screen, InitialsScreen):
            return EnterInitialsText(event.text)
        if event.type == pygame.MOUSEMOTION or (
            event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        ):
            return self._mouse_action(event)
        return None
