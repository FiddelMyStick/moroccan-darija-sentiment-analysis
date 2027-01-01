import tempfile
import unittest
from pathlib import Path

from darija_sentiment.baseline import ROOT
from darija_sentiment.data_tools.collect_supplement import collect, write_supplement
from darija_sentiment.data_tools.corpus_audit import script_profile


class SupplementTests(unittest.TestCase):
    def test_collect_deduplicates_and_limits(self):
        def fetch(video, page, limit):
            return [{"comment": "هادشي زوين", "comment_id": "a"},
                    {"comment": "هادشي خايب", "comment_id": "b"}]

        rows, errors = collect(["one", "two"], "fake", 2, 10, set(), fetch=fetch)
        self.assertEqual([r["id"] for r in rows], ["a", "b"])
        self.assertEqual(errors, [])

    def test_balanced_combined_sizes(self):
        rows = [{"video_id": "one", "id": str(i)} for i in range(1227)]
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            result = write_supplement(rows, Path(directory), [269, 268, 268, 268], [])
            self.assertEqual(result["combined_sizes"], [575] * 4)
            self.assertEqual(result["batch_sizes"], [306, 307, 307, 307])

    def test_script_profile(self):
        self.assertEqual(script_profile("زوين hello"), "arabic_and_latin")
