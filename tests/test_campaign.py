import unittest

from contracts.actions import GameAction
from contracts.levels import InvalidLevelCatalog, LevelDefinition, decode_level_catalog
from contracts.screens import GameScreen, ResultScreen
from contracts.simulation import GameplayEvent, LevelFinished, LevelOutcome, LevelStarted
from motor import BrickDestroyed, Campaign, LifeLost, decode_level_data


def level(level_id, row):
    return LevelDefinition(level_id, level_id, decode_level_data({"rows": [row]}))


class CampaignTest(unittest.TestCase):
    def play_until_event(self, campaign):
        for _ in range(150):
            events = campaign.step()
            if events:
                return events
        self.fail("la simulación no emitió el evento esperado")

    def test_paddle_bounds_and_ball_follows_before_launch(self):
        campaign = Campaign((level("uno", "#........."),))
        campaign.step((GameAction.MOVE_LEFT,) * 100)
        world = campaign.snapshot().world
        self.assertEqual(world.paddle.x, 0)
        self.assertEqual(world.ball.x, world.paddle.width / 2)
        campaign.step((GameAction.MOVE_RIGHT,) * 100)
        world = campaign.snapshot().world
        self.assertEqual(world.paddle.x + world.paddle.width, world.width)
        self.assertEqual(world.ball.x, world.width - world.paddle.width / 2)

    def test_ball_bounces_off_ceiling_wall_and_paddle(self):
        campaign = Campaign((level("uno", "#........."),))
        campaign.step((GameAction.PRIMARY, GameAction.MOVE_RIGHT) + (GameAction.MOVE_RIGHT,) * 11)
        previous = campaign.snapshot().world.ball
        bounces = []
        for _ in range(120):
            self.assertEqual(campaign.step(), ())
            world = campaign.snapshot().world
            ball = world.ball
            self.assertGreaterEqual(ball.x, ball.radius)
            self.assertLessEqual(ball.x, world.width - ball.radius)
            self.assertGreaterEqual(ball.y, ball.radius)
            if ball.vy > 0 > previous.vy:
                bounces.append("techo")
            if ball.vx < 0 < previous.vx:
                bounces.append("pared")
            if ball.vy < 0 < previous.vy:
                bounces.append("pala")
                break
            previous = ball
        self.assertEqual(bounces, ["techo", "pared", "pala"])
        self.assertEqual(campaign.snapshot().world.lives, 3)

    def test_brick_destruction_scores_and_reflects_ball(self):
        campaign = Campaign((level("uno", "#......#.."),))
        initial = campaign.snapshot()
        campaign.step((GameAction.PRIMARY,))
        self.assertEqual(self.play_until_event(campaign), (
            GameplayEvent(BrickDestroyed(initial.world.bricks[1], 100)),
        ))
        world = campaign.snapshot().world
        self.assertEqual(world.bricks, initial.world.bricks[:1])
        self.assertEqual(world.score, 100)
        self.assertGreater(world.ball.vy, 0)
        self.assertEqual(len(initial.world.bricks), 2)
        self.assertEqual(initial.world.score, 0)

    def test_level_advance_preserves_score_and_lives_and_emits_victory(self):
        campaign = Campaign((level("uno", ".......#.."), level("dos", ".......#..")))
        self.assertEqual(campaign.start(), (LevelStarted("uno"),))
        campaign.step((GameAction.MOVE_LEFT,) * 12 + (GameAction.PRIMARY,))
        self.assertEqual(self.play_until_event(campaign), (GameplayEvent(LifeLost(2)),))
        first_brick = campaign.snapshot().world.bricks[0]
        campaign.step((GameAction.PRIMARY,))
        self.assertEqual(self.play_until_event(campaign), (
            GameplayEvent(BrickDestroyed(first_brick, 100)),
            LevelFinished("uno", LevelOutcome.COMPLETED),
            LevelStarted("dos"),
        ))
        game = campaign.snapshot()
        self.assertIsInstance(game, GameScreen)
        self.assertEqual((game.level.id, game.tick, game.world.score, game.world.lives),
                         ("dos", 0, 100, 2))

        campaign.step((GameAction.PRIMARY,))
        events = self.play_until_event(campaign)
        self.assertEqual(events[-1], LevelFinished("dos", LevelOutcome.COMPLETED))
        result = campaign.snapshot()
        self.assertIsInstance(result, ResultScreen)
        self.assertEqual(result.outcome, LevelOutcome.COMPLETED)
        self.assertEqual(result.game.world.score, 200)
        self.assertEqual(result.game.world.bricks, ())
        self.assertEqual(campaign.step((GameAction.PRIMARY,)), ())
        self.assertEqual(campaign.snapshot(), result)

        self.assertEqual(campaign.start(), (LevelStarted("uno"),))
        game = campaign.snapshot()
        self.assertEqual((game.level.id, game.tick, game.world.score, game.world.lives),
                         ("uno", 0, 0, 3))

    def test_loss_of_last_life_emits_defeat_once(self):
        campaign = Campaign((level("uno", "#........."), level("dos", "#.........")))
        initial = campaign.snapshot()
        for lives in (2, 1, 0):
            campaign.step((GameAction.PRIMARY,))
            events = self.play_until_event(campaign)
            expected = (GameplayEvent(LifeLost(lives)),)
            if lives:
                game = campaign.snapshot()
                self.assertEqual(game.world.ball, initial.world.ball)
                self.assertEqual(game.world.bricks, initial.world.bricks)
                self.assertEqual(game.world.lives, lives)
            else:
                expected += (LevelFinished("uno", LevelOutcome.FAILED),)
            self.assertEqual(events, expected)
        result = campaign.snapshot()
        self.assertIsInstance(result, ResultScreen)
        self.assertEqual(result.outcome, LevelOutcome.FAILED)
        self.assertEqual(result.game.world.lives, 0)
        self.assertEqual(campaign.step(), ())
        self.assertEqual(campaign.snapshot(), result)

    def test_catalog_uses_rules_decoder(self):
        document = {
            "schema_version": 1,
            "levels": [{"id": "uno", "title": "Uno", "data": {"rows": ["#.", ".#"]}}],
        }
        campaign = Campaign(decode_level_catalog(document, decode_level_data))
        self.assertEqual(len(campaign.snapshot().world.bricks), 2)
        document["levels"][0]["data"]["rows"] = [".."]
        with self.assertRaises(InvalidLevelCatalog):
            decode_level_catalog(document, decode_level_data)
