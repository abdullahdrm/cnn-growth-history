"""CIFAR ResNet with deterministic, identity-initialized depth growth.

Uses torchvision's unmodified BasicBlock, a 3x3/stride-1 stem, no initial
pooling, and widths 64/128/256/512. Only active blocks exist as modules.
Stages passed to ``grow`` are numbered 1 through 4; block feature indices
are zero based. Checkpoint helpers cover the model and optimizer; callers
remain responsible for their data streams, schedulers, and training RNG.
"""

from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
import hashlib
from typing import Any, Iterable, Iterator, Mapping, Sequence

import torch
from torch import Tensor, nn
from torchvision.models.resnet import BasicBlock


BASE_DEPTHS = (1, 1, 1, 1)
TARGET_DEPTHS = (2, 2, 2, 2)
STAGE_WIDTHS = (64, 128, 256, 512)


@contextmanager
def _initialization_rng(seed: int) -> Iterator[None]:
    # torch.manual_seed also seeds accelerators; isolate only the CPU generator.
    with torch.random.fork_rng(devices=[]), torch.device("cpu"):
        torch.random.default_generator.manual_seed(seed)
        yield


def insertion_seed(growth_seed: int, stage: int) -> int:
    """Stable seed independent of base initialization and insertion order."""
    _validate_stage(stage)
    raw = f"cifar-resnet-basicblock-v1:{int(growth_seed)}:{stage}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little") % (2**63)


def _validate_stage(stage: int) -> None:
    if isinstance(stage, bool) or not isinstance(stage, int) or stage not in range(1, 5):
        raise ValueError("stage must be an integer from 1 through 4")


def _initialize(module: nn.Module) -> None:
    for child in module.modules():
        if isinstance(child, nn.Conv2d):
            nn.init.kaiming_normal_(child.weight, mode="fan_out", nonlinearity="relu")
        elif isinstance(child, nn.BatchNorm2d):
            nn.init.ones_(child.weight)
            nn.init.zeros_(child.bias)


class DynamicCifarResNet(nn.Module):
    """Grow [1,1,1,1] into [2,2,2,2] without replacing existing parameters.

    ``zero_init_inserted=False`` is for a randomly initialized deep control.
    It affects blocks active at construction only; ``grow`` defaults to
    identity initialization regardless of that constructor setting.
    """

    def __init__(
        self,
        *,
        base_seed: int = 0,
        growth_seed: int = 1,
        active_depths: Sequence[int] = BASE_DEPTHS,
        num_classes: int = 100,
        zero_init_inserted: bool = True,
    ) -> None:
        super().__init__()
        depths = tuple(active_depths)
        if len(depths) != 4 or any(type(depth) is not int or depth not in (1, 2) for depth in depths):
            raise ValueError("active_depths must contain four integers, each 1 or 2")
        if type(num_classes) is not int or num_classes < 1:
            raise ValueError("num_classes must be a positive integer")
        self.base_seed = int(base_seed)
        self.growth_seed = int(growth_seed)
        self.num_classes = num_classes
        self.zero_init_inserted = bool(zero_init_inserted)

        with _initialization_rng(self.base_seed):
            self.conv1 = nn.Conv2d(3, 64, 3, stride=1, padding=1, bias=False)
            self.bn1 = nn.BatchNorm2d(64)
            self.relu = nn.ReLU(inplace=True)
            inplanes = 64
            for stage, planes in enumerate(STAGE_WIDTHS, 1):
                stride = 1 if stage == 1 else 2
                downsample = None
                if stride != 1 or inplanes != planes:
                    downsample = nn.Sequential(
                        nn.Conv2d(inplanes, planes, 1, stride=stride, bias=False),
                        nn.BatchNorm2d(planes),
                    )
                setattr(self, f"layer{stage}", nn.Sequential(BasicBlock(inplanes, planes, stride, downsample)))
                inplanes = planes
            self.avgpool = nn.AdaptiveAvgPool2d((1, 1))
            self.fc = nn.Linear(512, num_classes)
            _initialize(self)

        for stage, depth in enumerate(depths, 1):
            if depth == 2:
                self.grow(stage, zero_init=self.zero_init_inserted)

    @property
    def active_depths(self) -> tuple[int, ...]:
        return tuple(len(getattr(self, f"layer{stage}")) for stage in range(1, 5))

    def architecture_config(self) -> dict[str, Any]:
        return {
            "base_seed": self.base_seed,
            "growth_seed": self.growth_seed,
            "active_depths": list(self.active_depths),
            "num_classes": self.num_classes,
            "zero_init_inserted": self.zero_init_inserted,
        }

    def named_blocks(self) -> Iterator[tuple[str, BasicBlock]]:
        """Feature names and modules, suitable for external diagnostic hooks."""
        for stage in range(1, 5):
            for index, block in enumerate(getattr(self, f"layer{stage}")):
                yield f"stage{stage}.block{index}", block

    def grow(
        self,
        stage: int,
        optimizer: torch.optim.Optimizer | None = None,
        fixed_x: Tensor | None = None,
        *,
        optimizer_group: int = 0,
        zero_init: bool = True,
        atol: float = 1e-5,
        rtol: float = 1e-5,
    ) -> dict[str, Any]:
        """Append one block; optionally register it once in a new optimizer group.

        The new group copies the selected group's current options, including
        its current LR. Existing parameter objects and momentum buffers are
        untouched. A repeated insertion raises before changing either object.
        With fixed_x, train/eval logits and every existing feature must pass
        elementwise atol + rtol * abs(before) checks on the model's device.
        A failed check rolls back the insertion and raises RuntimeError.
        Return a JSON-compatible event; fixed_x=None explicitly skips probes.
        Call between optimization steps, before any next forward pass.
        """
        _validate_stage(stage)
        layer = getattr(self, f"layer{stage}")
        if len(layer) == TARGET_DEPTHS[stage - 1]:
            raise ValueError(f"stage {stage} is already at target depth")
        if atol < 0 or rtol < 0:
            raise ValueError("identity tolerances must be nonnegative")
        before_depths = list(self.active_depths)
        old_parameters = dict(self.named_parameters())
        old_optimizer_state = []
        options: dict[str, Any] = {}
        if optimizer is not None:
            _optimizer_parameter_names(self, optimizer)
            if type(optimizer_group) is not int or not 0 <= optimizer_group < len(optimizer.param_groups):
                raise ValueError("optimizer_group is out of range")
            options = {
                key: deepcopy(value)
                for key, value in optimizer.param_groups[optimizer_group].items()
                if key not in ("params", "param_names")
            }
            old_optimizer_state = [(parameter, state, _cpu_snapshot(state))
                                   for parameter, state in optimizer.state.items()]
        reference = layer[0].conv1.weight
        before_probes = {}
        if fixed_x is not None:
            fixed_x = fixed_x.detach().to(device=reference.device, dtype=reference.dtype)
            for mode, training in (("train", True), ("eval", False)):
                with self.diagnostics(training=training, capture=False):
                    before_probes[mode] = self.forward_features(fixed_x)
        with _initialization_rng(insertion_seed(self.growth_seed, stage)):
            block = BasicBlock(STAGE_WIDTHS[stage - 1], STAGE_WIDTHS[stage - 1])
            _initialize(block)
            if zero_init:
                nn.init.zeros_(block.bn2.weight)
                nn.init.zeros_(block.bn2.bias)
        block.to(device=reference.device, dtype=reference.dtype)
        if reference.is_contiguous(memory_format=torch.channels_last):
            block.to(memory_format=torch.channels_last)
        block.train(layer.training)
        new_parameters = list(block.parameters())
        new_names = [f"layer{stage}.1.{name}" for name, _ in block.named_parameters()]
        layer.add_module("1", block)
        identity = {}
        try:
            for mode, training in (("train", True), ("eval", False)):
                if fixed_x is not None:
                    with self.diagnostics(training=training, capture=False):
                        after = self.forward_features(fixed_x)
                    identity[mode] = _identity_comparison(before_probes[mode], after, atol, rtol)
                    if not identity[mode]["passed"]:
                        raise RuntimeError(f"{mode} identity check failed at stage {stage}: {identity[mode]}")
            if optimizer is not None:
                group = {**options, "params": new_parameters}
                if "param_names" in optimizer.param_groups[0]:
                    group["param_names"] = new_names
                optimizer.add_param_group(group)
        except Exception:
            del layer[1]
            raise
        current_parameters = dict(self.named_parameters())
        preserved = all(current_parameters[name] is parameter for name, parameter in old_parameters.items())
        optimizer_checks: dict[str, Any] = {"checked": optimizer is not None}
        if optimizer is not None:
            _optimizer_parameter_names(self, optimizer)
            state_preserved = len(optimizer.state) == len(old_optimizer_state) and all(
                optimizer.state.get(parameter) is state and _state_equal(snapshot, _cpu_snapshot(state))
                for parameter, state, snapshot in old_optimizer_state
            )
            fresh_state = all(parameter not in optimizer.state for parameter in new_parameters)
            optimizer_checks.update({
                "existing_state_preserved": state_preserved,
                "new_parameters_have_no_state": fresh_state,
                "all_active_registered_once": True,
                "param_group_count": len(optimizer.param_groups),
            })
            if not state_preserved or not fresh_state:
                raise RuntimeError("optimizer state changed unexpectedly during insertion")
        if not preserved:
            raise RuntimeError("existing parameter objects changed during insertion")
        return {
            "stage": stage,
            "before_depths": before_depths,
            "after_depths": list(self.active_depths),
            "initialization_seed": insertion_seed(self.growth_seed, stage),
            "initialization": "zero" if zero_init else "random",
            "new_parameter_names": new_names,
            "new_parameter_count": sum(parameter.numel() for parameter in new_parameters),
            "existing_parameter_objects_preserved": preserved,
            "identity_checked": fixed_x is not None,
            "identity": identity,
            "optimizer": optimizer_checks,
            "device": str(reference.device),
            "dtype": str(reference.dtype),
        }

    def forward_features(
        self, x: Tensor, capture: Iterable[str] | None = None
    ) -> tuple[Tensor, dict[str, Tensor]]:
        """Return classifier logits and requested attached features (all by default).

        Keys: stem, stage1..stage4, gap, and stageN.block0/block1 for active
        blocks. An empty capture collects nothing. Features retain autograd;
        use ``diagnostics`` for detached, BN-neutral probe snapshots.
        """
        requested = None if capture is None else set(capture)
        available = {"stem", "gap", *(f"stage{stage}" for stage in range(1, 5)),
                     *(name for name, _ in self.named_blocks())}
        if requested is not None and requested - available:
            raise ValueError(f"unknown or inactive features: {sorted(requested - available)}")
        features: dict[str, Tensor] = {}

        def record(name: str, value: Tensor) -> None:
            if requested is None or name in requested:
                features[name] = value

        x = self.relu(self.bn1(self.conv1(x)))
        record("stem", x)
        for stage in range(1, 5):
            for index, block in enumerate(getattr(self, f"layer{stage}")):
                x = block(x)
                record(f"stage{stage}.block{index}", x)
            record(f"stage{stage}", x)
        pooled = torch.flatten(self.avgpool(x), 1)
        record("gap", pooled)
        return self.fc(pooled), features

    def forward(self, x: Tensor, *, return_features: bool = False) -> Any:
        logits, features = self.forward_features(x, None if return_features else ())
        return (logits, features) if return_features else logits

    @contextmanager
    def diagnostics(
        self, *, training: bool | None = False, capture: bool = True
    ) -> Iterator[dict[str, dict[str, Tensor]]]:
        """Capture latest activations/residuals without changing BN state or modes.

        ``training=True`` probes batch statistics; False probes running stats;
        None preserves mixed per-module modes. This context disables gradients
        and restores running mean, variance, counters, and modes on exceptions.
        Hooks observe the active architecture at entry.
        """
        modes = {module: module.training for module in self.modules()}
        buffers = [(buffer, buffer.detach().clone())
                   for module in self.modules() if isinstance(module, nn.BatchNorm2d)
                   for buffer in module.buffers(recurse=False)]
        captured: dict[str, dict[str, Tensor]] = {"activations": {}, "residuals": {}}
        handles = []

        def capture_output(kind: str, name: str, alias: str | None = None):
            def hook(module: nn.Module, inputs: tuple[Tensor, ...], output: Tensor) -> None:
                # BasicBlock mutates bn2's output in-place after its hook fires.
                snapshot = output.detach().clone()
                if name == "gap":
                    snapshot = snapshot.flatten(1)
                captured[kind][name] = snapshot
                if alias is not None:
                    captured[kind][alias] = snapshot
            return hook

        try:
            if training is not None:
                self.train(training)
            if capture:
                handles.append(self.relu.register_forward_hook(capture_output("activations", "stem")))
                handles.append(self.avgpool.register_forward_hook(capture_output("activations", "gap")))
                for stage in range(1, 5):
                    layer = getattr(self, f"layer{stage}")
                    for index, block in enumerate(layer):
                        name = f"stage{stage}.block{index}"
                        alias = f"stage{stage}" if index == len(layer) - 1 else None
                        handles.append(block.register_forward_hook(capture_output("activations", name, alias)))
                        handles.append(block.bn2.register_forward_hook(capture_output("residuals", name)))
            with torch.no_grad():
                yield captured
        finally:
            for handle in handles:
                handle.remove()
            with torch.no_grad():
                for buffer, value in buffers:
                    buffer.copy_(value)
            for module, mode in modes.items():
                module.training = mode


def build_model(
    seed: int,
    architecture: Sequence[int] = BASE_DEPTHS,
    extra_init: str = "zero",
    *,
    num_classes: int = 100,
    growth_seed: int | None = None,
) -> DynamicCifarResNet:
    """Construct a scratch-trained CIFAR model, sharing base weights across arms.

    seed is the base initialization seed. Supply growth_seed for the protocol's
    separate namespace; otherwise it is derived reproducibly from seed.
    """
    if extra_init not in ("zero", "random"):
        raise ValueError("extra_init must be 'zero' or 'random'")
    if growth_seed is None:
        raw = f"cifar-resnet-growth-v1:{int(seed)}".encode("ascii")
        growth_seed = int.from_bytes(hashlib.sha256(raw).digest()[:8], "little") % (2**63)
    return DynamicCifarResNet(base_seed=seed, growth_seed=growth_seed,
                             active_depths=architecture, num_classes=num_classes,
                             zero_init_inserted=extra_init == "zero")


def _identity_comparison(
    before: tuple[Tensor, dict[str, Tensor]],
    after: tuple[Tensor, dict[str, Tensor]],
    atol: float,
    rtol: float,
) -> dict[str, Any]:
    deltas = {}
    passed = True
    references = {"logits": before[0], **before[1]}
    candidates = {"logits": after[0], **after[1]}
    for name, reference in references.items():
        candidate = candidates[name]
        finite = bool(torch.isfinite(reference).all() and torch.isfinite(candidate).all())
        same = finite and bool(torch.isclose(candidate, reference, atol=atol, rtol=rtol).all())
        passed = passed and same
        deltas[name] = float((candidate - reference).abs().max()) if finite else None
    return {"passed": passed, "atol": atol, "rtol": rtol,
            "max_abs_logit_delta": deltas.pop("logits"), "feature_max_abs_delta": deltas}


def _state_equal(left: Any, right: Any) -> bool:
    if isinstance(left, Tensor):
        return isinstance(right, Tensor) and torch.equal(left, right)
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_state_equal(left[key], right[key]) for key in left)
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(_state_equal(a, b) for a, b in zip(left, right))
    return left == right


def _optimizer_parameter_names(
    model: nn.Module, optimizer: torch.optim.Optimizer
) -> dict[int, str]:
    names = {id(parameter): name for name, parameter in model.named_parameters()}
    registered = [id(parameter) for group in optimizer.param_groups for parameter in group["params"]]
    if len(registered) != len(set(registered)):
        raise ValueError("optimizer contains duplicate parameters")
    if set(registered) != set(names):
        raise ValueError("optimizer must contain exactly the active model parameters")
    if any(id(parameter) not in names for parameter in optimizer.state):
        raise ValueError("optimizer has state for an inactive or foreign parameter")
    return names


def _cpu_snapshot(value: Any) -> Any:
    if isinstance(value, Tensor):
        return value.detach().cpu().clone()
    if isinstance(value, dict):
        return {key: _cpu_snapshot(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_cpu_snapshot(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_cpu_snapshot(item) for item in value)
    return deepcopy(value)


def optimizer_state_dict_by_name(model: nn.Module, optimizer: torch.optim.Optimizer) -> dict[str, Any]:
    """Portable snapshot whose parameter groups and state use stable names."""
    names = _optimizer_parameter_names(model, optimizer)
    return {
        "optimizer_class": f"{type(optimizer).__module__}.{type(optimizer).__qualname__}",
        "defaults": _cpu_snapshot(optimizer.defaults),
        "state": {names[id(parameter)]: _cpu_snapshot(value) for parameter, value in optimizer.state.items()},
        "param_groups": [
            {**{key: _cpu_snapshot(value) for key, value in group.items() if key not in ("params", "param_names")},
             "params": [names[id(parameter)] for parameter in group["params"]]}
            for group in optimizer.param_groups
        ],
    }


def optimizer_from_named_state(
    model: nn.Module,
    saved: Mapping[str, Any],
    optimizer_cls: type[torch.optim.Optimizer] = torch.optim.SGD,
) -> torch.optim.Optimizer:
    """Rebuild groups in saved order, then restore momentum by parameter name."""
    expected_class = f"{optimizer_cls.__module__}.{optimizer_cls.__qualname__}"
    if saved["optimizer_class"] != expected_class:
        raise ValueError(f"checkpoint requires {saved['optimizer_class']}, got {expected_class}")
    parameters = dict(model.named_parameters())
    ordered_names = [name for group in saved["param_groups"] for name in group["params"]]
    if len(ordered_names) != len(set(ordered_names)) or set(ordered_names) != set(parameters):
        raise ValueError("saved optimizer groups must name every active parameter exactly once")
    if set(saved["state"]) - set(parameters):
        raise ValueError("saved optimizer has state for an inactive or unknown parameter")
    groups = []
    indexed_groups = []
    indices = {name: index for index, name in enumerate(ordered_names)}
    for group in saved["param_groups"]:
        options = {key: deepcopy(value) for key, value in group.items() if key not in ("params", "param_names")}
        groups.append({**options, "params": [parameters[name] for name in group["params"]]})
        indexed_groups.append({**options, "params": [indices[name] for name in group["params"]],
                               "param_names": list(group["params"])})
    optimizer = optimizer_cls(groups, **deepcopy(saved["defaults"]))
    optimizer.load_state_dict({
        "param_groups": indexed_groups,
        "state": {indices[name]: deepcopy(value) for name, value in saved["state"].items()},
    })
    return optimizer


def make_checkpoint(model: DynamicCifarResNet, optimizer: torch.optim.Optimizer) -> dict[str, Any]:
    """Return an independent CPU snapshot, safe to hand to torch.save."""
    return {
        "version": 1,
        "architecture": model.architecture_config(),
        "model_state": _cpu_snapshot(model.state_dict()),
        "module_modes": {name: module.training for name, module in model.named_modules()},
        "optimizer_state": optimizer_state_dict_by_name(model, optimizer),
    }


def load_checkpoint(
    checkpoint: Mapping[str, Any],
    *,
    device: str | torch.device = "cpu",
    optimizer_cls: type[torch.optim.Optimizer] = torch.optim.SGD,
) -> tuple[DynamicCifarResNet, torch.optim.Optimizer]:
    """Restore architecture and named optimizer groups without reseeding callers."""
    if checkpoint["version"] != 1:
        raise ValueError("unsupported checkpoint version")
    model = DynamicCifarResNet(**checkpoint["architecture"])
    model.to(device=device, dtype=checkpoint["model_state"]["conv1.weight"].dtype)
    model.load_state_dict(checkpoint["model_state"], strict=True)
    modules = dict(model.named_modules())
    if set(checkpoint["module_modes"]) != set(modules):
        raise ValueError("checkpoint module modes do not match the active architecture")
    for name, mode in checkpoint["module_modes"].items():
        modules[name].training = mode
    optimizer = optimizer_from_named_state(model, checkpoint["optimizer_state"], optimizer_cls)
    return model, optimizer
