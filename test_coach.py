import unittest
from coach import schedule, replay, clean_topic
from datetime import date

class TestSchedule(unittest.TestCase):
    def test_valid_parentheses_sequence(self):
        result = schedule(0, 0, 2.5, "good")
        self.assertEqual(result, (1, 1, 2.5))

        result = schedule(*result, "good")
        self.assertEqual(result, (2, 6, 2.5))

        result = schedule(*result, "hard")
        self.assertEqual(result, (3, 7, 2.35))

        result = schedule(*result, "good")
        self.assertEqual(result, (4, 16, 2.35))

    def test_again_resets(self):
        result = schedule(3, 16, 2.5, "again")
        self.assertEqual(result, (0, 1, 2.3))

    def test_ease_never_below_floor(self):
        result = schedule(3, 16, 1.4, "again")
        self.assertEqual(result, (0, 1, 1.3))

    def test_easy_raises_ease(self):
        result = schedule(3, 16, 2.5, "easy")
        self.assertEqual(result, (4, 40, 2.65))

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            schedule(3, 16, 2.5, "banana")

    def test_messy_hard(self):
        result = schedule(3, 16, 2.5, " Hard ")
        self.assertEqual(result, (4, 19, 2.35))

    def test_replay_gives_next_date(self):
        history = [("2026-12-01", "good"), ("2026-12-02", "good")]
        self.assertEqual(replay(history), (2, 6, 2.5, date(2026, 12, 8)))
        self.assertEqual(replay([]), (0, 0, 2.5, None))

    def test_clean_topic_gives_official_spelling(self):
        self.assertEqual(clean_topic(" sliding window "), "Sliding Window")

    def test_clean_topic_refuses_unknown(self):
        with self.assertRaises(ValueError):
            clean_topic("DP")

if __name__ == "__main__":
    unittest.main()
