import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from darija_sentiment.training.track_runs import track_finetuned


class TrackingTests(unittest.TestCase):
    def test_finetuned_tracking_skips_duplicate(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "metrics.json").write_text(json.dumps({"representation": "test"}), encoding="utf-8")
            mlflow, client = MagicMock(), MagicMock()
            client.search_runs.return_value = [object()]
            self.assertEqual(track_finetuned(mlflow, client, "1", path), "already recorded")
            mlflow.start_run.assert_not_called()
