"""Coordinación de pantallas, campaña, audio y clasificación local."""

from string import ascii_letters

from contracts.actions import (
    EnterInitialsText, GameAction, GlobalAction, InitialsAction, InputAction, MovePaddle,
)
from contracts.levels import LevelDefinition
from contracts.screens import (
    CreditsScreen, GameScreen, InitialsScreen, LevelSummary, MenuScreen, OptionsScreen,
    PausedScreen, ResultScreen, ScoreEntry, ScoresScreen, ScreenSnapshot,
)
from motor import Campaign, LevelData, WorldView

from .audio import MixerAudioOutput
from .puntuaciones import JsonScoreRepository, Score


CREDITS_SECONDS = 2.0
STEP_SECONDS = 1 / 60
SCORE_LIMIT = 10
MUSIC_VOLUME = 0.35
EFFECTS_VOLUME = 0.65


def ranking(scores: tuple[Score, ...]) -> tuple[Score, ...]:
    return tuple(sorted(scores, key=lambda score: score.points, reverse=True)[:SCORE_LIMIT])


class Application:
    def __init__(
        self,
        levels: tuple[LevelDefinition[LevelData], ...],
        scores: JsonScoreRepository,
        audio: MixerAudioOutput,
    ) -> None:
        self.campaign = Campaign(levels)
        self.menu = MenuScreen(tuple(LevelSummary(level.id, level.title) for level in levels))
        self.repository = scores
        self.scores = ranking(scores.load())
        self.audio = audio
        self.music = True
        self.effects = True
        self.screen: ScreenSnapshot[WorldView] = CreditsScreen(("Campaña local",))
        self.credits_remaining = CREDITS_SECONDS
        self.step_time = 0.0
        self.game_actions: list[GameAction | MovePaddle] = []
        self.pending_result: ResultScreen[WorldView] | None = None

    def update(self, actions: tuple[InputAction, ...], elapsed: float) -> bool:
        # ESC prevalece incluso sobre un GUARDAR en el mismo lote de eventos.
        if GlobalAction.QUIT in actions:
            return False

        previous = self.screen
        for action in actions:
            self._handle(action)
            if type(self.screen) is not type(previous):
                return True

        if isinstance(self.screen, CreditsScreen):
            self.credits_remaining -= elapsed
            if self.credits_remaining <= 0:
                self.screen = self.menu
        elif isinstance(self.screen, GameScreen):
            self.step_time += min(elapsed, 0.25)
            while self.step_time >= STEP_SECONDS and isinstance(self.screen, GameScreen):
                self.step_time -= STEP_SECONDS
                self.audio.play(self.campaign.step(self.game_actions))
                self.game_actions.clear()
                self.screen = self.campaign.snapshot()
                if isinstance(self.screen, ResultScreen):
                    self._finish(self.screen)
        return True

    def _handle(self, action: InputAction) -> None:
        screen = self.screen
        if isinstance(screen, CreditsScreen):
            if action is GlobalAction.CONTINUE:
                self.screen = self.menu
        elif isinstance(screen, MenuScreen):
            if action is GlobalAction.START_GAME:
                self._start()
            elif action is GlobalAction.OPEN_SCORES:
                self._show_scores()
            elif action is GlobalAction.OPEN_OPTIONS:
                self._show_options()
        elif isinstance(screen, GameScreen):
            if action is GlobalAction.PAUSE:
                self.game_actions.clear()
                self.audio.stop_music()
                self.screen = PausedScreen(screen)
            elif isinstance(action, (GameAction, MovePaddle)):
                self.game_actions.append(action)
        elif isinstance(screen, PausedScreen) and action is GlobalAction.RESUME:
            self.audio.start_music()
            self.screen = screen.game
        elif isinstance(screen, ResultScreen) and action is GlobalAction.RESTART_LEVEL:
            self._start()
        elif isinstance(screen, OptionsScreen) and action in (
            GlobalAction.TOGGLE_MUSIC, GlobalAction.TOGGLE_EFFECTS,
        ):
            if action is GlobalAction.TOGGLE_MUSIC:
                self.music = not self.music
            else:
                self.effects = not self.effects
            self.audio.set_volume(
                music=MUSIC_VOLUME if self.music else 0,
                effects=EFFECTS_VOLUME if self.effects else 0,
            )
            self._show_options()
        elif isinstance(screen, InitialsScreen):
            self._handle_initials(screen, action)
        elif isinstance(screen, (PausedScreen, ResultScreen, ScoresScreen, OptionsScreen)):
            if action is GlobalAction.OPEN_MENU:
                self.screen = self.menu

    def _start(self) -> None:
        self.step_time = 0
        self.game_actions.clear()
        self.audio.play(self.campaign.start())
        self.screen = self.campaign.snapshot()

    def _finish(self, result: ResultScreen[WorldView]) -> None:
        points = result.game.world.score
        if self._qualifies(points):
            self.pending_result = result
            self.screen = InitialsScreen("", points)

    def _qualifies(self, points: int) -> bool:
        return len(self.scores) < SCORE_LIMIT or points > self.scores[-1].points

    def _handle_initials(self, screen: InitialsScreen, action: InputAction) -> None:
        if isinstance(action, EnterInitialsText):
            letters = "".join(letter.upper() for letter in action.text if letter in ascii_letters)
            self.screen = InitialsScreen((screen.initials + letters)[:3], screen.score)
        elif action is InitialsAction.BACKSPACE:
            self.screen = InitialsScreen(screen.initials[:-1], screen.score)
        elif action is InitialsAction.SUBMIT and len(screen.initials) == 3:
            result = self.pending_result
            assert result is not None
            try:
                self.scores = ranking(self.repository.load())
                if self._qualifies(screen.score):
                    entry = Score(result.game.level.id, screen.initials, screen.score)
                    scores = ranking(self.scores + (entry,))
                    self.repository.save(scores)
                    self.scores = scores
            except (OSError, ValueError):
                self.screen = InitialsScreen(screen.initials, screen.score, "No se pudo guardar la marca")
                return
            self.pending_result = None
            self._show_scores()

    def _show_scores(self) -> None:
        self.screen = ScoresScreen(tuple(ScoreEntry(score.player, score.points) for score in self.scores))

    def _show_options(self) -> None:
        lines = () if self.audio.enabled else ("Audio no disponible",)
        self.screen = OptionsScreen(lines, self.music, self.effects)
