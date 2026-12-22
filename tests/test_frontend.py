import os
import unittest
from unittest.mock import patch

import pygame

from vibecoded_breakout.actions import Action
from vibecoded_breakout.frontend import Keyboard, play


class FrontendTests(unittest.TestCase):
    def setUp(self):
        driver = patch.dict(os.environ, SDL_VIDEODRIVER="dummy")
        driver.start()
        self.addCleanup(driver.stop)
        pygame.display.init()
        self.addCleanup(pygame.display.quit)

    def test_arrows(self):
        for key, action in ((pygame.K_LEFT, Action.MOVE_LEFT),
                            (pygame.K_RIGHT, Action.MOVE_RIGHT)):
            keys = {pygame.K_LEFT: False, pygame.K_RIGHT: False, key: True}
            with patch.object(pygame.key, "get_pressed", return_value=keys):
                self.assertEqual(Keyboard().poll(), {action})

    def test_exit_events(self):
        for event in (pygame.event.Event(pygame.QUIT),
                      pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)):
            pygame.event.post(event)
            self.assertEqual(Keyboard().poll(), {Action.QUIT})

    def test_frame_limit(self):
        with patch.object(pygame.display, "flip", wraps=pygame.display.flip) as flip:
            play(3)
            self.assertEqual(flip.call_count, 3)
        self.assertFalse(pygame.display.get_init())
