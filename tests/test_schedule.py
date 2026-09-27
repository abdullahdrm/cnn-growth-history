import json
from pathlib import Path
import unittest

from schedule import GrowthMonitor, learning_rate

CFG = json.loads((Path(__file__).resolve().parents[1] / "config/final_candidate_config.json").read_text())


class ScheduleTests(unittest.TestCase):
    def test_patience_and_post_insertion_reset(self):
        monitor = GrowthMonitor()
        for epoch in range(1, 10):
            self.assertIsNone(monitor.observe(epoch, 4.0, CFG))
        event = monitor.observe(10, 4.0, CFG)
        self.assertFalse(event["forced_growth"])
        self.assertEqual(event["stage"], 1)
        monitor.inserted(10, 4.0)
        for epoch in range(11, 15):
            self.assertIsNone(monitor.observe(epoch, 4.0, CFG))
        self.assertEqual(monitor.observe(15, 4.0, CFG)["stage"], 2)

    def test_force_cap_and_final_depth(self):
        monitor = GrowthMonitor()
        for epoch in range(1, 201):
            event = monitor.observe(epoch, 5.0 - epoch * 0.001, CFG)
            if epoch % 50:
                self.assertIsNone(event)
            else:
                self.assertTrue(event["forced_growth"])
                monitor.inserted(epoch, 5.0 - epoch * 0.001)
        self.assertIsNone(monitor.observe(201, 5.0, CFG))
        self.assertEqual(monitor.events, 4)

    def test_lr_is_global_and_reaches_locked_endpoints(self):
        self.assertAlmostEqual(learning_rate(1, 30, CFG), 0.01)
        self.assertAlmostEqual(learning_rate(5, 30, CFG), 0.1)
        self.assertAlmostEqual(learning_rate(30, 30, CFG), 0.1)
        self.assertAlmostEqual(learning_rate(31, 30, CFG), 0.1)
        self.assertAlmostEqual(learning_rate(110, 30, CFG), 0.00001)
        self.assertAlmostEqual(learning_rate(29, None, CFG), 0.1)


if __name__ == "__main__":
    unittest.main()
