from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from adaptadores.aplicacion import Application, CREDITS_SECONDS, STEP_SECONDS
from adaptadores.audio import MixerAudioOutput
from adaptadores.niveles import PackagedLevelRepository
from adaptadores.puntuaciones import JsonScoreRepository, Score
from contracts.actions import EnterInitialsText, GameAction, GlobalAction, InitialsAction
from contracts.levels import LevelDefinition
from contracts.screens import CreditsScreen, GameScreen, InitialsScreen, MenuScreen, ResultScreen, ScoresScreen
from motor import decode_level_data


def level(row):
    return LevelDefinition("uno", "Uno", decode_level_data({"rows": [row]}))


class ApplicationTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repository = JsonScoreRepository(Path(directory.name) / "scores.json")
        self.levels = (level(".......#.."),)

    def app(self):
        return Application(self.levels, self.repository, MixerAudioOutput(enabled=False))

    def start(self, app):
        app.update((), CREDITS_SECONDS)
        app.update((GlobalAction.START_GAME,), 0)

    def launch(self, app):
        app.update((GameAction.PRIMARY,), STEP_SECONDS)
        for _ in range(150):
            app.update((), STEP_SECONDS)

    def test_packaged_campaign_starts_at_first_level(self):
        self.levels = PackagedLevelRepository(
            decode_level_data, "recursos/ladrillos.json"
        ).load_catalog()
        app = self.app()
        self.assertIsInstance(app.screen, CreditsScreen)
        app.update((), CREDITS_SECONDS - 0.1)
        self.assertIsInstance(app.screen, CreditsScreen)
        self.start(app)
        self.assertIsInstance(app.screen, GameScreen)
        self.assertEqual(app.screen.level.id, self.levels[0].id)
        self.assertEqual(app.screen.tick, 0)

    def test_victory_requires_three_letters_and_persists_on_confirmation(self):
        app = self.app()
        self.start(app)
        self.launch(app)
        self.assertEqual(app.screen, InitialsScreen("", 100))
        app.update((EnterInitialsText("a1b"), InitialsAction.SUBMIT), 0)
        self.assertEqual(app.screen, InitialsScreen("AB", 100))
        self.assertEqual(self.repository.load(), ())
        app.update((InitialsAction.BACKSPACE, EnterInitialsText("cde"), InitialsAction.SUBMIT), 0)
        self.assertIsInstance(app.screen, ScoresScreen)
        self.assertEqual(self.repository.load(), (Score("uno", "ACD", 100),))
        restarted = self.app()
        restarted.update((GlobalAction.CONTINUE,), 0)
        restarted.update((GlobalAction.OPEN_SCORES,), 0)
        self.assertEqual(restarted.screen, app.screen)

    def test_last_life_opens_initials_and_quit_preempts_save(self):
        self.levels = (level("#........."),)
        app = self.app()
        self.start(app)
        for _ in range(3):
            self.launch(app)
        self.assertEqual(app.screen, InitialsScreen("", 0))
        app.update((EnterInitialsText("ABC"),), 0)
        self.assertFalse(app.update((InitialsAction.SUBMIT, GlobalAction.QUIT), 0))
        self.assertEqual(self.repository.load(), ())

    def test_full_table_rejects_tie_and_replaces_last_for_higher_score(self):
        top = tuple(Score("uno", "TOP", 220 - 10 * index) for index in range(9))
        self.repository.save((Score("uno", "END", 100),) + top)
        app = self.app()
        self.start(app)
        self.launch(app)
        self.assertIsInstance(app.screen, ResultScreen)
        self.assertEqual(self.repository.load(), (Score("uno", "END", 100),) + top)

        self.repository.save((Score("uno", "END", 90),) + top)
        app = self.app()
        self.start(app)
        self.launch(app)
        app.update((EnterInitialsText("NEW"), InitialsAction.SUBMIT), 0)
        self.assertEqual(self.repository.load(), top + (Score("uno", "NEW", 100),))
        self.assertEqual(len(app.screen.entries), 10)

    def test_quit_from_credits_menu_game_scores_and_options(self):
        transitions = (
            (),
            (GlobalAction.CONTINUE,),
            (GlobalAction.CONTINUE, GlobalAction.START_GAME),
            (GlobalAction.CONTINUE, GlobalAction.OPEN_SCORES),
            (GlobalAction.CONTINUE, GlobalAction.OPEN_OPTIONS),
        )
        for path in transitions:
            with self.subTest(path=path):
                app = self.app()
                for action in path:
                    app.update((action,), 0)
                if path == (GlobalAction.CONTINUE,):
                    self.assertIsInstance(app.screen, MenuScreen)
                previous = app.screen
                self.assertFalse(app.update((GlobalAction.QUIT,), CREDITS_SECONDS))
                self.assertIs(app.screen, previous)
