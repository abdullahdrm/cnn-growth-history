import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import torch

import common
import train
from data import CIFAR100Data, get_batch
from model import optimizer_state_dict_by_name


class TrainerTests(unittest.TestCase):
    def test_mps_device_alias_is_not_a_backend_change(self):
        self.assertTrue(train.same_backend("mps:0", "mps"))
        self.assertTrue(train.same_backend("mps", torch.device("mps:0")))
        self.assertTrue(train.same_backend("cpu:0", "cpu"))
        self.assertFalse(train.same_backend("cpu", "mps"))
        self.assertFalse(train.same_backend("mps:1", "mps"))

    def test_partial_epoch_resume_matches_uninterrupted_cpu(self):
        torch.set_num_threads(2)
        cfg = common.read_json(common.ROOT / "config/final_candidate_config.json")
        cfg["training"]["batch_size"] = 4
        cfg["training"]["checkpoint_every_batches"] = 1
        rng = np.random.default_rng(907)
        images = rng.integers(0, 256, (12, 3, 32, 32), dtype=np.uint8)
        data = CIFAR100Data(images, np.arange(12), np.arange(12) % 3,
                            {"train": np.arange(8), "dev": np.arange(8, 10), "probe": np.arange(10, 12)})
        device = torch.device("cpu")
        dev_plan = train.clean_plan(data, cfg)
        fixed = get_batch(data, dev_plan, 0).images
        config_hash = common.json_digest(cfg)
        with tempfile.TemporaryDirectory() as tmp, patch.object(train, "ROOT", Path(tmp)), patch.object(common, "ROOT", Path(tmp)):
            model, opt, state = train.initialize(907, "PROGRESSIVE_P5", cfg, device)
            manifest = {"runs": {}}
            with patch.object(train, "STOP_REQUESTED", True):
                with self.assertRaises(train.TrainingInterrupted):
                    train.train_epoch(model, opt, state, data, cfg, config_hash, manifest, device, dev_plan, fixed)
            path = train.checkpoint_path(state)
            self.assertEqual(state["epoch_state"]["next_batch"], 1)
            resumed, resumed_opt, resumed_state = train.restore_run(path, config_hash, device)
            train.train_epoch(resumed, resumed_opt, resumed_state, data, cfg, config_hash, manifest, device, dev_plan, fixed)
            control, control_opt, control_state = train.initialize(907, "PROGRESSIVE_P5", cfg, device)
            train.train_epoch(control, control_opt, control_state, data, cfg, config_hash, manifest, device, dev_plan, fixed)
            for name, value in control.state_dict().items():
                self.assertTrue(torch.equal(value, resumed.state_dict()[name]), name)
            a = optimizer_state_dict_by_name(control, control_opt)
            b = optimizer_state_dict_by_name(resumed, resumed_opt)
            for name in a["state"]:
                self.assertTrue(torch.equal(a["state"][name]["momentum_buffer"], b["state"][name]["momentum_buffer"]))
            for key in ("train_loss", "train_accuracy", "dev_loss", "dev_accuracy", "plan_hash"):
                self.assertEqual(control_state["history"][0][key], resumed_state["history"][0][key])


if __name__ == "__main__":
    unittest.main()
