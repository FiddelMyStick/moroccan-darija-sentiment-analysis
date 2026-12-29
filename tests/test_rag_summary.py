import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from experiments.rag_summary import read_comments, retrieve, summarize, validate_summary


class RagSummaryTests(unittest.TestCase):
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

    def test_llm_response_with_fake_server(self):
        evidence = [{"id": "C001", "label": "Positive", "text": "زوين"}]
        summary = {"positive": [{"theme": "Praise", "evidence": ["C001"]}], "negative": []}
        response = {"choices": [{"message": {"content": json.dumps(summary)}}]}
        with patch("experiments.rag_summary.urlopen", return_value=io.BytesIO(json.dumps(response).encode())):
            self.assertEqual(summarize(evidence, "http://localhost:8080", "test"), summary)

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            retrieve([], per_class=0)
