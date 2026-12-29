import json
import tempfile
import unittest
from pathlib import Path

from darija_sentiment.baseline import ROOT, labeled_rows, normalize, predict, train


class BaselineTests(unittest.TestCase):
    def test_normalization_preserves_sentiment_cues(self):
        self.assertEqual(normalize("  ماشي مزيان ❤️ <br> https://example.org "), "ماشي مزيان ❤️")

    def test_duplicate_and_conflicting_labels(self):
        rows = [{"comment": " زوين ", "label": 1}, {"comment": "زوين", "label": 1},
                {"comment": "لا", "label": 0}, {"comment": "لا", "label": 1},
                {"comment": "", "label": None}]
        examples, audit = labeled_rows(rows)
        self.assertEqual(examples, [("زوين", 1)])
        self.assertEqual(audit, {"invalid_rows": 1, "conflicting_texts": 1, "duplicate_rows": 2})

    def test_train_and_predict_round_trip(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            root = Path(directory)
            data = root / "data.json"
            rows = [{"comment": f"زوين مزيان {i}", "label": 1} for i in range(10)]
            rows += [{"comment": f"خايب عيب {i}", "label": 0} for i in range(10)]
            data.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
            report = train(data, root / "model")
            self.assertEqual(report["test_count"], 4)
            result = predict(data, root / "model/model.joblib", root / "predictions.json")
            self.assertEqual(result["summary"]["predicted"], 20)
            self.assertEqual(result["predictions"][0]["row_index"], 0)


if __name__ == "__main__":
    unittest.main()
