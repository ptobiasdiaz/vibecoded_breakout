import unittest

from vibecoded_breakout.actions import Action
from vibecoded_breakout.loop import run
from vibecoded_breakout.state import GameState
from vibecoded_breakout.update import update


class ScriptedInput:
    def __init__(self, *frames):
        self.frames = iter(frames)
        self.closed = False

    def poll(self):
        return next(self.frames)

    def close(self):
        self.closed = True


class RecordingRenderer:
    def __init__(self):
        self.frames = []
        self.closed = False

    def render(self, state):
        self.frames.append(state)

    def close(self):
        self.closed = True


class CoreTests(unittest.TestCase):
    def test_loop_uses_elapsed_seconds_and_stops_before_rendering_quit(self):
        controls = ScriptedInput(
            {Action.MOVE_RIGHT}, {Action.MOVE_LEFT}, {Action.QUIT, Action.MOVE_RIGHT}
        )
        renderer = RecordingRenderer()
        ticks = iter([10, 10.25, 10.75, 11])
        final = run(controls, renderer, clock=ticks.__next__)
        self.assertEqual(renderer.frames, [GameState(0.75), GameState(0.25)])
        self.assertEqual(final, GameState(0.25, running=False))
        self.assertTrue(controls.closed)
        self.assertTrue(renderer.closed)

    def test_movement_limits_and_opposing_actions(self):
        initial = GameState()
        self.assertEqual(update(initial, {Action.MOVE_LEFT}, 2), GameState(0))
        self.assertEqual(update(initial, {Action.MOVE_RIGHT}, 2), GameState(1))
        both = {Action.MOVE_LEFT, Action.MOVE_RIGHT}
        self.assertEqual(update(initial, both, 1), initial)

    def test_invalid_time(self):
        for seconds in (-1, float("nan"), float("inf")):
            with self.subTest(seconds=seconds), self.assertRaises(ValueError):
                update(GameState(), set(), seconds)

    def test_stopped_game_skips_poll_and_render(self):
        renderer = RecordingRenderer()
        stopped = GameState(running=False)
        self.assertEqual(run(ScriptedInput(), renderer, state=stopped), stopped)
        self.assertEqual(renderer.frames, [])

    def test_render_error_closes_both_adapters(self):
        class BrokenRenderer(RecordingRenderer):
            def render(self, state):
                raise RuntimeError("render")

        controls = ScriptedInput(set())
        renderer = BrokenRenderer()
        with self.assertRaisesRegex(RuntimeError, "render"):
            run(controls, renderer)
        self.assertTrue(controls.closed)
        self.assertTrue(renderer.closed)
