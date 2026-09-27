import copy
import unittest
from analysis import _behavior_summary, _representation_summary, _decision


SEEDS = [11, 22, 33, 44, 55]
METHODS = ["PROGRESSIVE_P5", "ONE_SHOT_P5", "DEEP_FROM_START_RANDOM", "DEEP_FROM_START_ZERORES", "SHALLOW_CONTINUE"]


class AnalysisTests(unittest.TestCase):
    def test_mixed_sign_large_effect_does_not_pass_resource_screen(self):
        rows = []
        for seed, delta in zip(SEEDS, [.1, .1, .1, -.1, -.01]):
            for method in METHODS:
                metrics = {c: {"accuracy": .5, "cross_entropy": 2.} for c in ("CLEAN", "ALIGNED", "INDEPENDENT", "WRONG")}
                metrics.update(S_true=.4 + (delta if method == "PROGRESSIVE_P5" else 0),
                               G_wrong=.1, G_clean=.05, flip_rate=.1, wrong_superclass_attraction=.1)
                rows.append({"run_id": f"{seed}_{method}", "seed": seed, "method": method,
                             "metrics": metrics, "evaluation_available": True})
        summary = _behavior_summary(rows, SEEDS, METHODS)
        self.assertGreater(summary["screens"]["S_true"]["mean"], .02)
        self.assertFalse(summary["screens"]["S_true"]["passed"])
        self.assertFalse(summary["screen_passed"])
        self.assertEqual(summary["screens"]["S_true"]["same_sign_seeds"], 3)

    def test_running_is_pending_and_not_a_negative_or_technical_verdict(self):
        behavior = {"screen_passed": None, "clean_accuracy_delta": {"optimization_confound_flag": None}}
        representation = {"complete": False, "screen_passed": None}
        decision = _decision({"status": "RUNNING"}, [], behavior, representation, [])
        self.assertIsNone(decision["recommendation"])
        self.assertEqual(decision["verdict"], "PENDING")


if __name__ == "__main__":
    unittest.main()
