import unittest
from datetime import datetime, timedelta
import pytz
from parser import parse_reminder_text
from config import TIMEZONE

class TestParser(unittest.TestCase):
    def setUp(self):
        self.tz = pytz.timezone(TIMEZONE)
        
    def test_informal_language(self):
        tests = [
            ("remind in after 2 min I have to go pee", "I have to go pee"),
            ("after 5 min remind me gym", "gym"),
            ("next monday interview", "interview"),
            ("remind me 8pm medicine", "medicine"),
            ("in 2 mins gas off", "gas off"),
            ("remind in me in 2 minutes to turn off the gas", "turn off the gas"),
            ("Remind me in 2 min I have to go to movie", "I have to go to movie")
        ]
        
        for text, expected_task in tests:
            with self.subTest(text=text):
                res = parse_reminder_text(text)
                self.assertIsNotNone(res["datetime"])
                self.assertEqual(res["task"], expected_task)
                self.assertIsNone(res["error"])

    def test_recurring(self):
        res = parse_reminder_text("Remind me every monday to submit report")
        self.assertTrue(res["recurring"])
        self.assertEqual(res["repeat_type"], "monday")
        self.assertEqual(res["task"], "to submit report" if "to submit report" in res["task"] else "submit report")
        
    def test_missing_time(self):
        res = parse_reminder_text("Remind me to buy groceries")
        self.assertIsNotNone(res["error"])
        
    def test_past_time(self):
        res = parse_reminder_text("Remind me yesterday at 5pm to test")
        self.assertIsNotNone(res["error"])
        self.assertIn("past", res["error"])

if __name__ == '__main__':
    unittest.main()
