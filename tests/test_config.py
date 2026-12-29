import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from darija_sentiment.baseline import ROOT
from darija_sentiment.config import youtube_key
from darija_sentiment.youtube import youtube_request


class ConfigTests(unittest.TestCase):
    def test_file_precedes_environment(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            path = Path(directory) / ".env"
            path.write_text('YOUTUBE_API_KEY="file-value"\n', encoding="utf-8")
            with patch.dict(os.environ, {"YOUTUBE_API_KEY": "environment-value"}):
                self.assertEqual(youtube_key(path), "file-value")
                path.write_text("YOUTUBE_API_KEY=\n", encoding="utf-8")
                self.assertEqual(youtube_key(path), "environment-value")

    def test_network_failure_is_reported(self):
        with patch("darija_sentiment.youtube.urlopen", side_effect=URLError("unavailable")), \
                patch("darija_sentiment.youtube.time.sleep"), \
                self.assertRaisesRegex(RuntimeError, "network connection failed after 3 attempts"):
            youtube_request("channels", {}, "example")

    def test_json_response(self):
        with patch("darija_sentiment.youtube.urlopen", return_value=io.BytesIO(b'{"items": []}')):
            self.assertEqual(youtube_request("channels", {}, "example"), {"items": []})
