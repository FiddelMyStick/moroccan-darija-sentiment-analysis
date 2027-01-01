import tempfile
import unittest
from os import environ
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
    def test_configured_bearer_token_protects_api_and_stats(self):
        with (tempfile.TemporaryDirectory(dir=ROOT) as directory,
              patch("darija_sentiment.api.ModelRegistry", return_value=FakeRegistry()),
              patch("darija_sentiment.api.LOG_DIR", Path(directory)),
              patch.dict(environ, {"API_BEARER_TOKEN": "test-service-token"}),
              TestClient(app) as client):
            self.assertEqual(client.get("/health").status_code, 200)
            self.assertEqual(client.post("/v1/predict", json={"comments": ["زوين"]}).status_code, 401)
            self.assertEqual(client.get("/stats").status_code, 401)
            headers = {"Authorization": "Bearer test-service-token"}
            self.assertEqual(client.post("/v1/predict", json={"comments": ["زوين"]},
                                         headers=headers).status_code, 200)
            self.assertEqual(client.get("/stats", headers=headers).status_code, 200)

    def test_optional_summary_does_not_block_predictions(self):
        with (tempfile.TemporaryDirectory(dir=ROOT) as directory,
              patch("darija_sentiment.api.ModelRegistry", return_value=FakeRegistry()),
              patch("darija_sentiment.api.LOG_DIR", Path(directory)),
              patch.dict(environ, {"LLM_BASE_URL": "", "LLM_MODEL": ""}),
              TestClient(app) as client):
            response = client.post("/v1/predict", json={"comments": ["زوين"], "generate_summary": True})
            self.assertEqual(response.status_code, 200)
            self.assertIn("summary_error", response.json())
            self.assertEqual(response.json()["summary"]["count"], 1)

    def test_optional_summary_returns_generated_evidence(self):
        generated = {"themes": {"positive": [], "negative": []}, "evidence": []}
        with (tempfile.TemporaryDirectory(dir=ROOT) as directory,
              patch("darija_sentiment.api.ModelRegistry", return_value=FakeRegistry()),
              patch("darija_sentiment.api.LOG_DIR", Path(directory)),
              patch.dict(environ, {"LLM_BASE_URL": "http://localhost:8080", "LLM_MODEL": "test"}),
              patch("darija_sentiment.api.generate_summary", return_value=generated) as generate,
              TestClient(app) as client):
            response = client.post("/v1/predict", json={"comments": ["زوين"], "generate_summary": True})
            self.assertEqual(response.json()["generated_summary"], generated)
            generate.assert_called_once()
            self.assertEqual(generate.call_args.args[-1], "en")
            response = client.post("/v1/predict", json={"comments": ["زوين"], "generate_summary": True,
                                                        "theme_language": "fr"})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(generate.call_args.args[-1], "fr")
            self.assertEqual(client.post("/v1/predict", json={"comments": ["زوين"],
                                                              "theme_language": "xx"}).status_code, 422)

    def test_optional_summary_failure_preserves_predictions(self):
        with (tempfile.TemporaryDirectory(dir=ROOT) as directory,
              patch("darija_sentiment.api.ModelRegistry", return_value=FakeRegistry()),
              patch("darija_sentiment.api.LOG_DIR", Path(directory)),
              patch.dict(environ, {"LLM_BASE_URL": "http://localhost:8080", "LLM_MODEL": "test"}),
              patch("darija_sentiment.api.generate_summary", side_effect=OSError),
              TestClient(app) as client):
            response = client.post("/v1/predict", json={"comments": ["زوين"], "generate_summary": True})
            self.assertEqual(response.status_code, 200)
            self.assertIn("summary_error", response.json())
            self.assertEqual(len(response.json()["predictions"]), 1)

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

    def test_request_youtube_key_overrides_server_key_without_logging_it(self):
        page = {"items": [{"snippet": {"topLevelComment": {"id": "one", "snippet": {"textDisplay": "زوين"}}}}]}
        with (tempfile.TemporaryDirectory(dir=ROOT) as directory,
              patch("darija_sentiment.api.ModelRegistry", return_value=FakeRegistry()),
              patch("darija_sentiment.api.LOG_DIR", Path(directory)),
              patch("darija_sentiment.api.youtube_key", return_value="server-key"),
              patch("darija_sentiment.api.youtube_page", return_value=page) as youtube_page,
              TestClient(app) as client):
            response = client.post("/v1/predict", json={"video": "https://youtu.be/CWecwbiF-3Y"},
                                   headers={"X-YouTube-API-Key": "caller-key"})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(youtube_page.call_args.args[0], "caller-key")
            log_text = (Path(directory) / "predictions.jsonl").read_text(encoding="utf-8")
            self.assertNotIn("caller-key", log_text)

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
