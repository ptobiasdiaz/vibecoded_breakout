from importlib.resources import files

import pygame

from .actions import Action
from .loop import run
from .state import GameState


class Keyboard:
    def __init__(self, frames: int | None = None):
        self.remaining = frames

    def poll(self) -> set[Action]:
        if self.remaining == 0:
            return {Action.QUIT}
        if self.remaining is not None:
            self.remaining -= 1

        actions = set()
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                return {Action.QUIT}
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            actions.add(Action.MOVE_LEFT)
        if keys[pygame.K_RIGHT]:
            actions.add(Action.MOVE_RIGHT)
        return actions

    def close(self) -> None:
        pass


class Scene:
    def __init__(self):
        resources = files(__package__).joinpath("resources")
        self.screen = pygame.display.set_mode((800, 500))
        title = resources.joinpath("title.txt").read_text(encoding="utf-8")
        pygame.display.set_caption(title.strip())
        with resources.joinpath("paddle.svg").open("rb") as stream:
            self.paddle = pygame.image.load(stream, "paddle.svg").convert_alpha()
        self.clock = pygame.time.Clock()
        self.background = pygame.Surface(self.screen.get_size())
        self.background.fill("#101933")
        for row, color in enumerate(("#ff707d", "#ffae67", "#ffdf80", "#67ecdf")):
            for column in range(10):
                brick = pygame.Rect(43 + column * 72, 54 + row * 30, 66, 24)
                pygame.draw.rect(self.background, color, brick, border_radius=4)

    def render(self, state: GameState) -> None:
        self.screen.blit(self.background, (0, 0))
        travel = self.screen.get_width() - self.paddle.get_width()
        x = round(travel * state.paddle_position)
        self.screen.blit(self.paddle, (x, 440))
        pygame.display.flip()
        self.clock.tick(60)

    def close(self) -> None:
        pygame.display.quit()


def play(frames: int | None = None) -> None:
    pygame.display.init()
    try:
        scene = Scene()
    except Exception:
        pygame.display.quit()
        raise
    run(Keyboard(frames), scene)
