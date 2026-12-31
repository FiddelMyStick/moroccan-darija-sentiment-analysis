import unittest

from experiments.benchmark_prediction import measure
from experiments.monitoring_demo import run_demo


class MeasurementDemoTests(unittest.TestCase):
    def test_synthetic_drift(self):
        result = run_demo({"mean_length": 50, "arabic_fraction": 0.9, "positive_fraction": 0.56})
        self.assertFalse(result["scenarios"]["reference_like"]["drift"])
        shifted = result["scenarios"]["shifted"]
        self.assertTrue(shifted["drift"])
        self.assertTrue(all(shifted["flags"].values()))

    def test_benchmark_counts_warmup_and_repeats(self):
        calls = []
        result = measure(lambda batch: calls.append(len(batch)), [1, 4], warmup=1, repeats=2)
        self.assertEqual(calls, [1, 1, 1, 4, 4, 4])
        self.assertEqual([r["batch_size"] for r in result], [1, 4])
        self.assertTrue(all(r["mean_ms"] >= 0 for r in result))
        with self.assertRaises(ValueError):
            measure(lambda batch: None, [0], 0, 1)
