import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from darija_sentiment.api import app
from darija_sentiment.baseline import ROOT


class FakeRegistry:
    def predict(self, texts):
        return {"selected_model": "test", "summary": {"count": len(texts), "positive": len(texts),
                "negative": 0, "tied": 0, "positive_fraction": 1.0},
                "predictions": [{"comment": text, "label": 1, "consensus": 1, "models": {"test": 1}}
                                for text in texts]}


class ApiTests(unittest.TestCase):
    def test_video_prediction_flow(self):
        page = {"items": [{"snippet": {"topLevelComment": {"id": "one", "snippet": {"textDisplay": "زوين"}}}}]}
        with (tempfile.TemporaryDirectory(dir=ROOT) as directory,
              patch("darija_sentiment.api.ModelRegistry", return_value=FakeRegistry()),
              patch("darija_sentiment.api.LOG_DIR", Path(directory)),
              patch("darija_sentiment.api.youtube_key", return_value="test"),
              patch("darija_sentiment.api.youtube_page", return_value=page),
              TestClient(app) as client):
            response = client.post("/v1/predict", json={"video": "https://youtu.be/CWecwbiF-3Y", "limit": 5})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["predictions"][0]["comment"], "زوين")

    def test_health_prediction_and_validation(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory, \
                patch("darija_sentiment.api.ModelRegistry", return_value=FakeRegistry()), \
                patch("darija_sentiment.api.LOG_DIR", Path(directory)):
            with TestClient(app) as client:
                self.assertTrue(client.get("/health").json()["models_loaded"])
                response = client.post("/v1/predict", json={"comments": ["زوين"]})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["summary"]["positive"], 1)
                self.assertEqual(client.post("/v1/predict", json={}).status_code, 422)
                self.assertGreaterEqual(client.get("/stats").json()["requests"], 3)
            self.assertTrue((Path(directory) / "predictions.jsonl").exists())
