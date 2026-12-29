import tempfile
import unittest
from pathlib import Path

from darija_sentiment.model_bundle import FILES, digest, pack, unpack


class ModelBundleTests(unittest.TestCase):
    def test_round_trip_and_checksum(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            checkpoint = root / "checkpoint"
            for name in FILES:
                path = checkpoint / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(name.encode())
            bundle = root / "model.zip"
            pack(checkpoint, bundle)
            with self.assertRaises(ValueError):
                unpack(bundle, "0" * 64, root / "invalid")
            unpack(bundle, digest(bundle), root / "restored")
            for name in FILES:
                self.assertEqual((root / "restored" / name).read_bytes(), name.encode())
