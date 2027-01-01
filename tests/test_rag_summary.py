import io
import json
import tempfile
import unittest
from os import environ
from pathlib import Path
from unittest.mock import patch

from darija_sentiment.rag import (
    generate_summary,
    llm_timeout_seconds,
    make_messages,
    prediction_evidence,
    retrieve,
    summarize,
    validate_summary,
)
from experiments.rag_summary import read_comments


class RagSummaryTests(unittest.TestCase):
    def test_theme_language_is_explicit(self):
        self.assertIn("Write every theme in English", make_messages([])[0]["content"])
        self.assertIn("Write every theme in French", make_messages([], "fr")[0]["content"])
        with self.assertRaises(ValueError):
            make_messages([], "unknown")

    def test_prompt_treats_predictions_as_fallible(self):
        evidence = [{"id": "C001", "label": "Positive", "text": "الصوت خايب"}]
        messages = make_messages(evidence)
        system = messages[0]["content"]
        user = messages[1]["content"]
        self.assertIn("noisy classifier", system)
        self.assertIn("do not infer unstated causes", system)
        self.assertIn("if it complains or reports problems, omit it completely", system)
        self.assertIn("every cited comment", system)
        self.assertIn("<comments_json>", user)
        self.assertIn('"positive_candidates": [{"id": "C001", "text": "الصوت خايب"}]', user)

    def test_retrieval_and_evidence_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "comments.csv"
            path.write_text('Comment,Selected prediction\nزوين بزاف,Positive\nخايب بزاف,Negative\n', encoding="utf-8")
            evidence = retrieve(read_comments(path), per_class=1)
        self.assertEqual([r["label"] for r in evidence], ["Positive", "Negative"])
        valid = {"positive": [{"theme": "Praise", "evidence": ["C001"]}], "negative": []}
        self.assertEqual(validate_summary(valid, evidence), valid)
        invalid = {"positive": [{"theme": "Praise", "evidence": ["C002"]}], "negative": []}
        with self.assertRaises(ValueError):
            validate_summary(invalid, evidence)
        generic = {"positive": [{"theme": "Positive", "evidence": ["C001"]}], "negative": []}
        with self.assertRaises(ValueError):
            validate_summary(generic, evidence)

    def test_llm_response_with_fake_server(self):
        evidence = [{"id": "C001", "label": "Positive", "text": "زوين"}]
        summary = {"positive": [{"theme": "Praise", "evidence": ["C001"]}], "negative": []}
        response = {"choices": [{"message": {"content": json.dumps(summary)}}]}
        with (patch.dict(environ, {"LLM_TIMEOUT_SECONDS": "12.5"}),
              patch("darija_sentiment.rag.urlopen", return_value=io.BytesIO(json.dumps(response).encode())) as fake):
            self.assertEqual(summarize(evidence, "http://localhost:8080", "test"), summary)
            self.assertEqual(fake.call_args.kwargs["timeout"], 12.5)

    def test_invalid_llm_timeout_uses_short_default(self):
        with patch.dict(environ, {"LLM_TIMEOUT_SECONDS": "not-a-number"}):
            self.assertEqual(llm_timeout_seconds(), 45.0)

    def test_llm_can_omit_mislabeled_evidence(self):
        evidence = [{"id": "C001", "label": "Positive", "text": "الصوت خايب"}]
        summary = {"positive": [], "negative": []}
        response = {"choices": [{"message": {"content": json.dumps(summary)}}]}
        with patch("darija_sentiment.rag.urlopen", return_value=io.BytesIO(json.dumps(response).encode())):
            self.assertEqual(summarize(evidence, "http://localhost:8080", "test"), summary)

    def test_generated_summary_keeps_original_ids(self):
        predictions = [{"comment": "زوين", "label": 1}, {"comment": "زوين", "label": 1},
                       {"comment": "خايب", "label": 0}]
        self.assertEqual([r["id"] for r in prediction_evidence(predictions)], ["C001", "C003"])
        with patch("darija_sentiment.rag.summarize", return_value={"positive": [], "negative": []}):
            result = generate_summary(predictions, "http://localhost:8080", "test")
        self.assertEqual(len(result["evidence"]), 2)

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            retrieve([], per_class=0)
