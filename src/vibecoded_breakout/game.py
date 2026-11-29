"""Pygame entry point for Vibecoded Breakout."""

import pygame

from . import asset_files


def main() -> None:
    """Display the packaged sample until the window is closed."""
    sample = asset_files().joinpath("examples", "sample.txt").read_text(encoding="utf-8")

    pygame.init()
    try:
        screen = pygame.display.set_mode((640, 480))
        pygame.display.set_caption("Vibecoded Breakout")
        font = pygame.font.Font(None, 32)
        sample_surface = font.render(sample.strip(), True, (245, 245, 245))
        screen.fill((24, 28, 36))
        screen.blit(sample_surface, sample_surface.get_rect(center=screen.get_rect().center))
        pygame.display.flip()

        while pygame.event.wait().type != pygame.QUIT:
            pass
    finally:
        pygame.quit()
