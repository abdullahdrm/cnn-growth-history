import tempfile
from pathlib import Path
import unittest
import numpy as np
import torch

from metrics import (linear_cka_gram, linear_cka_direct_small, centered_gram_from_features,
                     top_pc_from_gram, behavior_from_probabilities, signed_filter_hungarian,
                     collect_probe_snapshot, compare_probe_snapshots)
from model import DynamicCifarResNet


class MetricTests(unittest.TestCase):
    def test_independent_direct_and_gram_agree(self):
        rng = np.random.default_rng(907)
        x, y = rng.normal(size=(20, 9)), rng.normal(size=(20, 7))
        self.assertAlmostEqual(linear_cka_gram(x, y)["cka"], linear_cka_direct_small(x, y), places=12)
        q = np.linalg.qr(rng.normal(size=(9, 9)))[0]
        for other in (x, x[:, ::-1], x @ q, 1e-8 * x, x + 3):
            self.assertAlmostEqual(linear_cka_gram(x, other)["cka"], 1.0, places=12)
        self.assertTrue(linear_cka_gram(x, np.ones_like(x))["degenerate"])
        self.assertIsNone(linear_cka_gram(x, np.ones_like(x))["cka"])
        gram, _ = centered_gram_from_features(x)
        self.assertAlmostEqual(top_pc_from_gram(gram, method="exact")["top_pc_variance_fraction"],
                               np.linalg.svd(x - x.mean(0), compute_uv=False)[0] ** 2 / np.trace(gram))

    def test_behavior_definitions_have_distinct_clean_and_wrong(self):
        y = np.array([0, 1, 0, 1])
        def probs(pred):
            return np.array([[0.9, 0.1] if p == 0 else [0.1, 0.9] for p in pred])
        data = {"CLEAN": probs([0, 1, 1, 1]), "ALIGNED": probs(y),
                "INDEPENDENT": probs([0, 0, 0, 0]), "WRONG": probs(1 - y)}
        r = behavior_from_probabilities(data, y, np.array([0, 1]))
        self.assertEqual(r["G_wrong"], 1.)
        self.assertEqual(r["G_clean"], .75)
        self.assertAlmostEqual(r["S_true"], .8)
        self.assertEqual(r["flip_rate"], 1.)
        self.assertEqual(r["wrong_superclass_attraction"], 1.)

    def test_snapshot_roundtrip_and_row_integrity(self):
        torch.set_num_threads(2)
        model = DynamicCifarResNet(base_seed=907, num_classes=100)
        x = torch.randn(4, 3, 32, 32)
        factory = lambda: iter([(x, torch.tensor([0, 1, 2, 3]), torch.arange(4))])
        with tempfile.TemporaryDirectory() as directory:
            a = collect_probe_snapshot(model, factory, Path(directory) / "a", expected_count=4,
                                       endpoints=("stage2",), top_pc_method="exact")
            b = collect_probe_snapshot(model, factory, Path(directory) / "b", expected_count=4,
                                       endpoints=("stage2",), top_pc_method="exact")
            for row in compare_probe_snapshots(a, b):
                self.assertAlmostEqual(row["cka"], 1.)
            b["sample_ids"] = list(reversed(b["sample_ids"]))
            with self.assertRaises(ValueError):
                compare_probe_snapshots(a, b)


if __name__ == "__main__":
    unittest.main()
