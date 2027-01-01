import unittest

from darija_sentiment.research.latin_experiment import compare, normalize_latin


class LatinExperimentTests(unittest.TestCase):
    def test_conservative_mapping(self):
        self.assertEqual(normalize_latin("zwin bzaf 😊 unknown"), "زوين بزاف 😊 unknown")
        self.assertEqual(normalize_latin("very good 😊"), "very good 😊")
        self.assertEqual(normalize_latin("هادشي زوين"), "هادشي زوين")

    def test_comparison(self):
        rows = [{"text": "zwin bzaf", "label": 1}]
        report = compare(rows, lambda texts: [int("زوين" in t) for t in texts])
        self.assertEqual(report["correct_before"], 0)
        self.assertEqual(report["correct_after"], 1)
