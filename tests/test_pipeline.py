import json
import tempfile
import unittest
from pathlib import Path

from darija_sentiment.data_tools.dataset import (
    ANNOTATIONS,
    HOLDOUT_ANNOTATOR,
    NAMES,
    prepare,
)
from darija_sentiment.representations import Word2VecFeatures
from darija_sentiment.text import clean_text


class PipelineTests(unittest.TestCase):
    def test_normalization_keeps_negation_and_emoji(self):
        self.assertEqual(clean_text(" <b>ماشي</b> زوين ❤️ https://example.org "), "ماشي زوين ❤️")

    def test_split_boundaries(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in NAMES:
                rows = [{"id": f"{name}-{i}", "comment": f"{name} example {i}", "label": i % 2,
                         "video_id": f"{name}-video-{i}"} for i in range(4)]
                (root / f"{name}.json").write_text(json.dumps(rows), encoding="utf-8")
            for name in ("legacy_youtube_train", "legacy_youtube_test"):
                rows = [{"comment": f"{name} example {i}", "label": i % 2, "video_id": f"{name}-{i}"}
                        for i in range(4)]
                (root / f"{name}.json").write_text(json.dumps(rows), encoding="utf-8")
            rows = [{"comment": f"msac example {i}", "label": i % 2, "source": "msac"} for i in range(10)]
            (root / "msac.json").write_text(json.dumps(rows), encoding="utf-8")
            splits, _ = prepare(root)
        self.assert_boundaries(splits)

    @unittest.skipUnless(ANNOTATIONS.exists(), "Local annotation data is not included in the repository")
    def test_local_data_boundaries(self):
        self.assert_boundaries(prepare()[0])

    def assert_boundaries(self, splits):
        keys = [{r["text_key"] for r in rows} for rows in splits.values()]
        for i, group in enumerate(keys):
            for other in keys[i + 1:]:
                self.assertFalse(group & other)
        self.assertTrue(all(r["annotator"] == HOLDOUT_ANNOTATOR for r in splits["test_holdout"]))
        self.assertTrue(all(r["annotator"] != HOLDOUT_ANNOTATOR for r in splits["train"]))
        train_videos = {r["video_id"] for r in splits["train"] if r["video_id"]}
        validation_videos = {r["video_id"] for r in splits["validation"] if r["video_id"]}
        self.assertFalse(train_videos & validation_videos)

    def test_word2vec_unseen_text(self):
        vectorizer = Word2VecFeatures(vector_size=8, epochs=2)
        vectorizer.fit(["زوين بزاف", "زوين بزاف", "خايب بزاف"])
        self.assertEqual(vectorizer.transform(["كلمةمجهولة"]).shape, (1, 8))
