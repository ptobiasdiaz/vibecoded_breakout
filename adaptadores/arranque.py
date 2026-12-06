"""Punto de entrada gráfico de la campaña."""

import sys

import pygame

from contracts.levels import InvalidLevelCatalog
from frontend import GameGeometry, PygameFrontend
from frontend.pygame_frontend import SIZE
from motor import Rect, WorldView, decode_level_data

from .aplicacion import Application
from .audio import MixerAudioOutput
from .niveles import PackagedLevelRepository
from .puntuaciones import JsonScoreRepository


def project_world(world: WorldView) -> GameGeometry:
    def bounds(rect: Rect) -> tuple[float, float, float, float]:
        return (rect.x / world.width, rect.y / world.height,
                rect.width / world.width, rect.height / world.height)

    ball = world.ball
    return GameGeometry(
        bounds(world.paddle),
        (ball.x / world.width, ball.y / world.height, ball.radius / world.height),
        tuple(bounds(brick) for brick in world.bricks),
        score=world.score,
        lives=world.lives,
    )


def main() -> int:
    audio = None
    try:
        levels = PackagedLevelRepository(decode_level_data, "recursos/ladrillos.json").load_catalog()
        pygame.display.init()
        surface = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("Campaña local")
        pygame.key.set_repeat(180, 34)
        frontend = PygameFrontend(surface, project_world)
        audio = MixerAudioOutput()
        application = Application(levels, JsonScoreRepository(), audio)
        clock = pygame.time.Clock()
        frontend.render(application.screen)
        while application.update(frontend.poll(), clock.get_time() / 1000):
            frontend.render(application.screen)
            clock.tick(60)
    except (InvalidLevelCatalog, OSError, ValueError, pygame.error) as error:
        print(f"Campaña local: {error}", file=sys.stderr)
        return 1
    finally:
        try:
            if audio is not None:
                audio.close()
        finally:
            pygame.quit()
    return 0
