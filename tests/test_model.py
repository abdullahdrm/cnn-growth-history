"""Fast CPU contracts for growth; no dataset, downloads, or training run."""

from copy import deepcopy
import io
import json
from pathlib import Path
import random
import sys
import unittest

import torch
from torch import nn
from torchvision.models.resnet import BasicBlock, ResNet

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import (  # noqa: E402
    BASE_DEPTHS,
    TARGET_DEPTHS,
    DynamicCifarResNet,
    build_model,
    insertion_seed,
    load_checkpoint,
    make_checkpoint,
    optimizer_from_named_state,
    optimizer_state_dict_by_name,
)


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.previous_threads = torch.get_num_threads()
        torch.set_num_threads(1)

    @classmethod
    def tearDownClass(cls):
        torch.set_num_threads(cls.previous_threads)

    def setUp(self):
        self.generator = torch.Generator().manual_seed(709)

    def batch(self, size=16):
        return torch.randn(2, 3, size, size, generator=self.generator), torch.tensor([2, 7])

    def step(self, model, optimizer, batch=None):
        x, labels = self.batch() if batch is None else batch
        model.train()
        optimizer.zero_grad(set_to_none=True)
        nn.functional.cross_entropy(model(x), labels).backward()
        optimizer.step()

    def assert_tree_equal(self, left, right):
        if isinstance(left, torch.Tensor):
            torch.testing.assert_close(left, right, rtol=0, atol=0)
        elif isinstance(left, dict):
            self.assertEqual(left.keys(), right.keys())
            for key in left:
                self.assert_tree_equal(left[key], right[key])
        elif isinstance(left, (list, tuple)):
            self.assertEqual(len(left), len(right))
            for first, second in zip(left, right):
                self.assert_tree_equal(first, second)
        else:
            self.assertEqual(left, right)

    def test_cifar_shapes_and_standard_torchvision_architecture(self):
        model = DynamicCifarResNet(active_depths=TARGET_DEPTHS).eval()
        self.assertEqual(model.conv1.kernel_size, (3, 3))
        self.assertEqual(model.conv1.stride, (1, 1))
        self.assertFalse(any(isinstance(module, nn.MaxPool2d) for module in model.modules()))
        self.assertEqual(sum(type(module) is BasicBlock for module in model.modules()), 8)
        x, _ = self.batch(32)
        with torch.no_grad():
            logits, features = model(x, return_features=True)
        self.assertEqual(logits.shape, (2, 100))
        for name, shape in {
            "stem": (2, 64, 32, 32), "stage1": (2, 64, 32, 32),
            "stage2": (2, 128, 16, 16), "stage3": (2, 256, 8, 8),
            "stage4": (2, 512, 4, 4), "gap": (2, 512),
        }.items():
            self.assertEqual(features[name].shape, shape)
        self.assertEqual(len(features), 14)
        with torch.random.fork_rng(devices=[]):
            reference = ResNet(BasicBlock, list(TARGET_DEPTHS), num_classes=100)
            reference.conv1 = nn.Conv2d(3, 64, 3, stride=1, padding=1, bias=False)
        reference.maxpool = nn.Identity()
        reference.load_state_dict(model.state_dict(), strict=True)
        reference.eval()
        with torch.no_grad():
            self.assert_tree_equal(reference(x), logits)

    def test_shared_base_and_predetermined_insertions(self):
        shallow = DynamicCifarResNet(base_seed=37, growth_seed=40)
        deep = DynamicCifarResNet(base_seed=37, growth_seed=41, active_depths=TARGET_DEPTHS)
        random_deep = DynamicCifarResNet(base_seed=37, growth_seed=41, active_depths=TARGET_DEPTHS,
                                         zero_init_inserted=False)
        for name, value in shallow.state_dict().items():
            self.assert_tree_equal(value, deep.state_dict()[name])
            self.assert_tree_equal(value, random_deep.state_dict()[name])
        ordered = DynamicCifarResNet(base_seed=91, growth_seed=41)
        for stage in (4, 1, 3, 2):
            ordered.grow(stage)
        for stage in range(1, 5):
            block = getattr(deep, f"layer{stage}")[1]
            self.assert_tree_equal(block.state_dict(), getattr(ordered, f"layer{stage}")[1].state_dict())
            random_block = getattr(random_deep, f"layer{stage}")[1]
            self.assert_tree_equal(block.conv1.weight, random_block.conv1.weight)
            self.assert_tree_equal(block.conv2.weight, random_block.conv2.weight)
            self.assertEqual(torch.count_nonzero(block.bn2.weight).item(), 0)
            self.assertEqual(torch.count_nonzero(block.bn2.bias).item(), 0)
            self.assertTrue(torch.all(random_block.bn2.weight == 1))
        shallow.grow(1)
        self.assertFalse(torch.equal(shallow.layer1[1].conv1.weight, deep.layer1[1].conv1.weight))
        self.assertEqual(len({insertion_seed(41, stage) for stage in range(1, 5)}), 4)

    def test_identity_in_train_and_eval_all_existing_features_and_bn(self):
        x, _ = self.batch(32)
        for training in (True, False):
            model = DynamicCifarResNet(base_seed=19).train(training)
            with torch.no_grad():
                with model.diagnostics(training=True):
                    model(x)
            for stage in (3, 1, 4, 2):
                state_before = deepcopy(model.state_dict())
                with model.diagnostics(training=training):
                    logits_before, features_before = model(x, return_features=True)
                self.assert_tree_equal(state_before, model.state_dict())
                old_parameters = dict(model.named_parameters())
                model.grow(stage)
                self.assertEqual(getattr(model, f"layer{stage}")[1].training, training)
                for name, parameter in old_parameters.items():
                    self.assertIs(parameter, dict(model.named_parameters())[name])
                with model.diagnostics(training=training) as diagnostics:
                    logits_after, features_after = model(x, return_features=True)
                self.assert_tree_equal(logits_before, logits_after)
                for name, feature in features_before.items():
                    self.assert_tree_equal(feature, features_after[name])
                residual = diagnostics["residuals"][f"stage{stage}.block1"]
                self.assertEqual(torch.count_nonzero(residual).item(), 0)
                self.assertGreater(torch.count_nonzero(diagnostics["activations"][f"stage{stage}.block1"]).item(), 0)
                for name, value in state_before.items():
                    self.assert_tree_equal(value, model.state_dict()[name])

    def test_actual_train_forward_preserves_existing_bn_updates(self):
        original = DynamicCifarResNet(base_seed=71)
        grown = deepcopy(original)
        for stage in (1, 2, 3, 4):
            grown.grow(stage)
        for _ in range(2):
            x, _ = self.batch()
            with torch.no_grad():
                self.assert_tree_equal(original(x), grown(x))
            for name, value in original.named_buffers():
                self.assert_tree_equal(value, dict(grown.named_buffers())[name])
        self.assertEqual(grown.layer4[1].bn2.num_batches_tracked.item(), 2)
        original.eval()
        grown.eval()
        with torch.no_grad():
            self.assert_tree_equal(original(x), grown(x))

    def test_diagnostics_restore_mixed_modes_buffers_and_hooks_on_failure(self):
        model = DynamicCifarResNet(active_depths=(2, 1, 1, 1)).train()
        model.layer2.eval()
        model.layer3[0].bn1.eval()
        modes = {name: module.training for name, module in model.named_modules()}
        before = deepcopy(model.state_dict())
        hooks = {name: len(module._forward_hooks) for name, module in model.named_modules()}
        x, _ = self.batch()
        with self.assertRaisesRegex(RuntimeError, "probe failure"):
            with model.diagnostics(training=True) as captured:
                model(x)
                self.assertFalse(torch.is_grad_enabled())
                self.assertEqual(model.bn1.num_batches_tracked.item(), 1)
                self.assertFalse(captured["activations"]["stem"].requires_grad)
                raise RuntimeError("probe failure")
        self.assertTrue(torch.is_grad_enabled())
        self.assert_tree_equal(before, model.state_dict())
        self.assertEqual(modes, {name: module.training for name, module in model.named_modules()})
        self.assertEqual(hooks, {name: len(module._forward_hooks) for name, module in model.named_modules()})
        with model.diagnostics(training=None):
            self.assertEqual(modes, {name: module.training for name, module in model.named_modules()})
            model(x)
        self.assert_tree_equal(before, model.state_dict())

    def test_growth_preserves_momentum_registers_once_and_learns(self):
        model = DynamicCifarResNet()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.03, momentum=0.9)
        self.step(model, optimizer)
        old_parameters = dict(model.named_parameters())
        old_momentum = {parameter: optimizer.state[parameter]["momentum_buffer"]
                        for parameter in old_parameters.values()}
        old_values = {parameter: buffer.clone() for parameter, buffer in old_momentum.items()}
        optimizer.param_groups[0]["lr"] = 0.007
        event = model.grow(2, optimizer, self.batch()[0])
        inserted = list(model.layer2[1].parameters())
        self.assertTrue(event["identity_checked"])
        self.assertTrue(event["identity"]["train"]["passed"])
        self.assertTrue(event["identity"]["eval"]["passed"])
        self.assertTrue(event["optimizer"]["existing_state_preserved"])
        self.assertTrue(event["optimizer"]["all_active_registered_once"])
        json.dumps(event, allow_nan=False)
        self.assertEqual(optimizer.param_groups[1]["lr"], 0.007)
        self.assertEqual(len(optimizer.param_groups), 2)
        self.assertFalse(any(parameter in optimizer.state for parameter in inserted))
        for parameter, buffer in old_momentum.items():
            self.assertIs(optimizer.state[parameter]["momentum_buffer"], buffer)
            self.assert_tree_equal(buffer, old_values[parameter])
        ids = [id(parameter) for group in optimizer.param_groups for parameter in group["params"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {id(parameter) for parameter in model.parameters()})
        with self.assertRaises(ValueError):
            model.grow(2, optimizer)
        self.assertEqual(len(optimizer.param_groups), 2)
        conv_before = model.layer2[1].conv1.weight.detach().clone()
        base_before = model.conv1.weight.detach().clone()
        self.step(model, optimizer)
        self.assert_tree_equal(conv_before, model.layer2[1].conv1.weight)
        self.assertGreater(torch.count_nonzero(model.layer2[1].bn2.weight).item(), 0)
        self.step(model, optimizer)
        self.assertFalse(torch.equal(conv_before, model.layer2[1].conv1.weight))
        self.assertFalse(torch.equal(base_before, model.conv1.weight))

    def test_inactive_parameters_never_exist_or_accumulate_optimizer_state(self):
        model = DynamicCifarResNet(growth_seed=99)
        pristine = DynamicCifarResNet(growth_seed=99, active_depths=TARGET_DEPTHS)
        optimizer = torch.optim.SGD(model.parameters(), lr=0.01, momentum=0.9, weight_decay=0.1)
        self.assertEqual(model.active_depths, BASE_DEPTHS)
        self.assertEqual(sum(type(module) is BasicBlock for module in model.modules()), 4)
        self.step(model, optimizer)
        self.assertTrue(all(".block1" not in name for name, _ in model.named_blocks()))
        self.assertFalse(any(name.startswith("layer4.1.") for name in model.state_dict()))
        saved = optimizer_state_dict_by_name(model, optimizer)
        self.assertEqual(set(saved["state"]), set(dict(model.named_parameters())))
        model.grow(4, optimizer)
        self.assert_tree_equal(model.layer4[1].state_dict(), pristine.layer4[1].state_dict())
        self.assertFalse(any(parameter in optimizer.state for parameter in model.layer4[1].parameters()))

    def test_cpu_resume_named_groups_and_future_growth_are_exact(self):
        model = DynamicCifarResNet(base_seed=31, growth_seed=32)
        params = list(model.named_parameters())
        # Saved order deliberately differs from model.parameters(), including groups.
        optimizer = torch.optim.SGD([
            {"params": [parameter for _, parameter in params[1::2]][::-1], "lr": 0.02},
            {"params": [parameter for _, parameter in params[::2]][::-1], "lr": 0.01},
        ], momentum=0.9, weight_decay=0.001)
        self.step(model, optimizer)
        model.grow(4, optimizer, optimizer_group=1)
        self.step(model, optimizer)
        model.grow(1, optimizer)
        model.layer2.eval()
        checkpoint = make_checkpoint(model, optimizer)
        stream = io.BytesIO()
        torch.save(checkpoint, stream)
        stream.seek(0)
        loaded = torch.load(stream, weights_only=True)
        rng_before = torch.get_rng_state().clone()
        resumed, resumed_optimizer = load_checkpoint(loaded)
        self.assert_tree_equal(rng_before, torch.get_rng_state())
        self.assert_tree_equal(make_checkpoint(model, optimizer), make_checkpoint(resumed, resumed_optimizer))
        checkpoint_copy = deepcopy(checkpoint)
        batch = self.batch()
        self.step(model, optimizer, batch)
        self.step(resumed, resumed_optimizer, batch)
        self.assert_tree_equal(make_checkpoint(model, optimizer), make_checkpoint(resumed, resumed_optimizer))
        model.grow(2, optimizer)
        resumed.grow(2, resumed_optimizer)
        batch = self.batch()
        self.step(model, optimizer, batch)
        self.step(resumed, resumed_optimizer, batch)
        self.assert_tree_equal(make_checkpoint(model, optimizer), make_checkpoint(resumed, resumed_optimizer))
        self.assert_tree_equal(checkpoint_copy, checkpoint)
        for group in resumed_optimizer.param_groups:
            self.assertTrue(all(isinstance(name, str) for name in group["param_names"]))

    def test_named_optimizer_rejects_malformed_membership(self):
        model = DynamicCifarResNet()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)
        saved = optimizer_state_dict_by_name(model, optimizer)
        for change in ("duplicate", "unknown", "missing", "foreign_state"):
            invalid = deepcopy(saved)
            if change == "duplicate":
                invalid["param_groups"][0]["params"].append("conv1.weight")
            elif change == "unknown":
                invalid["param_groups"][0]["params"][0] = "layer4.1.conv1.weight"
            elif change == "missing":
                invalid["param_groups"][0]["params"].pop()
            else:
                invalid["state"]["inactive"] = {}
            with self.assertRaises(ValueError):
                optimizer_from_named_state(model, invalid)
        partial = torch.optim.SGD(model.fc.parameters(), lr=0.1)
        with self.assertRaises(ValueError):
            model.grow(2, partial)
        self.assertEqual(model.active_depths, BASE_DEPTHS)
        with self.assertRaises(ValueError):
            optimizer_from_named_state(model, saved, torch.optim.Adam)

    def test_rng_nonperturbation_constructor_growth_and_probe(self):
        cpu_state = torch.get_rng_state().clone()
        python_state = random.getstate()
        model = DynamicCifarResNet(base_seed=114, growth_seed=118, active_depths=(1, 2, 1, 1))
        self.assert_tree_equal(cpu_state, torch.get_rng_state())
        model.grow(1)
        self.assert_tree_equal(cpu_state, torch.get_rng_state())
        x, _ = self.batch()
        with model.diagnostics(training=True):
            model(x)
        self.assert_tree_equal(cpu_state, torch.get_rng_state())
        self.assertEqual(python_state, random.getstate())

    def test_growth_uses_current_dtype_and_mode_and_feature_filter(self):
        model = DynamicCifarResNet().double().eval()
        model.grow(3)
        self.assertEqual(model.layer3[1].conv1.weight.dtype, torch.float64)
        self.assertFalse(model.layer3[1].training)
        x, _ = self.batch()
        with torch.no_grad():
            logits, features = model.forward_features(x.double(), {"stem", "stage3.block0", "gap"})
            self.assert_tree_equal(logits, model(x.double()))
        self.assertEqual(set(features), {"stem", "stage3.block0", "gap"})
        self.assertEqual(features["gap"].shape, (2, 512))
        with self.assertRaises(ValueError):
            model.forward_features(x.double(), {"stage4.block1"})
        for stage in (0, 5, True, 1.5):
            with self.assertRaises(ValueError):
                model.grow(stage)

    def test_builder_contract_shares_base_and_extra_weights_across_arms(self):
        shallow = build_model(22)
        zero = build_model(22, architecture=TARGET_DEPTHS)
        random_deep = build_model(22, architecture=TARGET_DEPTHS, extra_init="random")
        self.assertEqual(shallow.fc.out_features, 100)
        for name, value in shallow.state_dict().items():
            self.assert_tree_equal(value, zero.state_dict()[name])
            self.assert_tree_equal(value, random_deep.state_dict()[name])
        self.assert_tree_equal(zero.layer4[1].conv1.weight, random_deep.layer4[1].conv1.weight)
        with self.assertRaises(ValueError):
            build_model(22, extra_init="unknown")

    def test_failed_identity_rolls_back_without_changing_optimizer_or_bn(self):
        model = DynamicCifarResNet()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)
        self.step(model, optimizer)
        checkpoint = make_checkpoint(model, optimizer)
        x, _ = self.batch()
        with self.assertRaisesRegex(RuntimeError, "identity check failed"):
            model.grow(2, optimizer, x, zero_init=False)
        self.assert_tree_equal(checkpoint, make_checkpoint(model, optimizer))
        self.assertEqual(model.active_depths, BASE_DEPTHS)


if __name__ == "__main__":
    unittest.main()
