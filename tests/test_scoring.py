import unittest

from vibecoded_breakout.scoring import calculate_points


class ScoringTests(unittest.TestCase):
    def test_zero_streak_returns_base_points(self):
        self.assertEqual(calculate_points(10, 0), 10)

    def test_first_bonus_threshold(self):
        for streak_length, expected_points in ((2, 10), (3, 11), (4, 11)):
            with self.subTest(streak_length=streak_length):
                self.assertEqual(calculate_points(10, streak_length), expected_points)

    def test_bonus_accumulates_at_next_threshold(self):
        self.assertEqual(calculate_points(10, 6), 12)

    def test_negative_base_points_raise_value_error(self):
        with self.assertRaises(ValueError):
            calculate_points(-1, 3)

    def test_negative_streak_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            calculate_points(10, -1)
