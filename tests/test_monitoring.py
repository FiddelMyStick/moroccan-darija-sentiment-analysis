import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from darija_sentiment.drift import check


class DriftTests(unittest.TestCase):
    def test_flags_and_weighted_observations(self):
        reference = {"mean_length": 10, "arabic_fraction": 1.0, "positive_fraction": 0.5}
        rows = [{"count": 2, "mean_length": 10, "arabic_fraction": 1.0,
                 "summary": {"positive": 1, "negative": 1}},
                {"count": 2, "mean_length": 30, "arabic_fraction": 0.0,
                 "summary": {"positive": 2, "negative": 0}}]
        with tempfile.TemporaryDirectory() as folder, patch("darija_sentiment.drift.reference", return_value=reference):
            path = Path(folder) / "predictions.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            result = check(path)
        self.assertEqual(result["observed"]["mean_length"], 20)
        self.assertEqual(result["observed"]["positive_fraction"], 0.75)
        self.assertTrue(result["drift"])
        self.assertTrue(result["flags"]["script_shift"])
