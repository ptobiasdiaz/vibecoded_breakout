import unittest

from vibecoded_breakout.progression import calculate_level
from vibecoded_breakout.scoring import calculate_points


class CalculateLevelTests(unittest.TestCase):
    def test_progress_around_first_threshold(self):
        for progress, expected_level in ((9, 1), (10, 2), (11, 2)):
            with self.subTest(progress=progress):
                self.assertEqual(calculate_level(progress, (10, 20, 30)), expected_level)

    def test_progress_crosses_multiple_thresholds(self):
        self.assertEqual(calculate_level(35, (10, 20, 30, 40)), 4)

    def test_streak_points_raise_level_when_added_to_accumulated_progress(self):
        accumulated_progress = 8
        thresholds = (10, 20)
        points = calculate_points(base_points=1, streak_length=3)

        self.assertEqual(calculate_level(accumulated_progress, thresholds), 1)
        self.assertEqual(calculate_level(accumulated_progress + points, thresholds), 2)

    def test_empty_thresholds_leave_player_at_initial_level(self):
        self.assertEqual(calculate_level(35, ()), 1)

    def test_zero_threshold_is_reached_at_zero_progress(self):
        self.assertEqual(calculate_level(0, (0, 10)), 2)

    def test_negative_progress_raises_value_error(self):
        with self.assertRaises(ValueError):
            calculate_level(-1, (10, 20))

    def test_negative_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            calculate_level(10, (-5, 10, 20))
