import unittest

from darija_sentiment.research.variation_check import examples, summarize


class VariationTests(unittest.TestCase):
    def test_examples_and_summary(self):
        rows = examples()
        report = summarize(rows, [r["label"] for r in rows])
        self.assertEqual(report["pairs"], 8)
        self.assertEqual(report["variants"]["latin"], {"correct": 8, "count": 8})
        self.assertEqual(report["emoji_agrees_with_arabic"], 8)

    def test_mismatched_predictions(self):
        with self.assertRaises(ValueError):
            summarize(examples(), [])
