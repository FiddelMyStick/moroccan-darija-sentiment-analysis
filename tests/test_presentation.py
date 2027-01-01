import csv
import io
import unittest

from darija_sentiment.data_tools.import_candidates import script_type
from darija_sentiment.presentation import (
    comment_rows,
    csv_report,
    model_rows,
    summarize_labels,
)


class PresentationTests(unittest.TestCase):
    def test_summary_handles_ties(self):
        self.assertEqual(summarize_labels([1, 0, None]), {"count": 3, "positive": 1, "negative": 1,
                         "tied": 1, "positive_fraction": 0.5})
        self.assertIsNone(summarize_labels([None])["positive_fraction"])

    def test_report_preserves_comments_and_votes(self):
        rows = [{"comment": "زوين 😊", "label": 1, "consensus": None, "models": {"model/a": 1}}]
        self.assertEqual(comment_rows(rows)[0]["Model consensus"], "Tied")
        self.assertEqual(model_rows(rows)[0]["model/a"], "Positive")
        exported = list(csv.DictReader(io.StringIO(csv_report(rows))))
        self.assertEqual(exported[0]["Comment"], "زوين 😊")
        self.assertEqual(exported[0]["model/a"], "Positive")

    def test_script_detection(self):
        self.assertEqual(script_type("3lach"), "latin")
        self.assertEqual(script_type("زوين bravo"), "mixed")
        self.assertEqual(script_type("😊"), "other")
