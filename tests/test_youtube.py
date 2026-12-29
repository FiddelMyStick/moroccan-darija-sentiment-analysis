import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from darija_sentiment.baseline import ROOT
from darija_sentiment.predict_video import run_video
from darija_sentiment.youtube import fetch_comments, parse_video_id


class YoutubeTests(unittest.TestCase):
    def test_video_formats(self):
        video = "CWecwbiF-3Y"
        for value in (video, f"https://youtu.be/{video}",
                      f"https://www.youtube.com/watch?v={video}&t=5",
                      f"https://m.youtube.com/shorts/{video}",
                      f"https://www.youtube.com/embed/{video}"):
            self.assertEqual(parse_video_id(value), video)
        with self.assertRaises(ValueError):
            parse_video_id("https://example.org/watch?v=" + video)

    def test_pagination_and_limit(self):
        calls = []

        def page(video, token, size):
            calls.append((token, size))
            return {"items": [{"snippet": {"topLevelComment": {
                "id": str(len(calls)), "snippet": {"textDisplay": "زوين"}}}}],
                    "nextPageToken": "next" if token is None else "later"}

        result = fetch_comments("CWecwbiF-3Y", page, limit=2)
        self.assertEqual(len(result), 2)
        self.assertEqual(calls, [(None, 2), ("next", 1)])

    def test_repeated_token(self):
        with self.assertRaises(RuntimeError):
            fetch_comments("CWecwbiF-3Y", lambda *args: {"items": [], "nextPageToken": "same"})

    def test_video_flow_with_fake_api(self):
        page = {"items": [{"snippet": {"topLevelComment": {"id": "one", "snippet": {"textDisplay": "زوين"}}}}]}
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            with patch("darija_sentiment.predict_video.youtube_page", return_value=page), \
                    patch("darija_sentiment.predict_video.predict", return_value={"summary": {"predicted": 1}}):
                result = run_video("CWecwbiF-3Y", "fake", Path(directory) / "model", directory)
            self.assertEqual(result["predicted"], 1)
            self.assertTrue((Path(directory) / "comments.json").exists())
