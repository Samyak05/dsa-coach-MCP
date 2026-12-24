import unittest
from coach import schedule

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


if __name__ == "__main__":
    unittest.main()
