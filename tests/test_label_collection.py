import unittest

from darija_sentiment.data_tools.label_collection import arabic_candidate, fingerprint


class CollectionTests(unittest.TestCase):
    def test_script_heuristic(self):
        self.assertTrue(arabic_candidate("هادشي زوين"))
        self.assertFalse(arabic_candidate("bonjour tout le monde"))

    def test_fingerprint_normalizes_whitespace(self):
        self.assertEqual(fingerprint("  هادشي   زوين "), fingerprint("هادشي زوين"))
