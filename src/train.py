"""Resumable paired growth experiment; all test access belongs to finalization."""
from __future__ import annotations

import copy
import hashlib
import math
import os
import signal
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F

from common import (ROOT, METHODS, cpu_copy, digest, json_digest, ledger, now,
                    read_json, save_torch, sync, write_json)
from data import make_epoch_plan, iter_batches, EpochPlan
from model import (DynamicCifarResNet, make_checkpoint, load_checkpoint,
                   optimizer_state_dict_by_name)
from schedule import GrowthMonitor, learning_rate

STOP_REQUESTED = False


class TrainingInterrupted(Exception):
    pass


def request_stop(signum, frame):
    global STOP_REQUESTED
    STOP_REQUESTED = True
    print(f"Signal {signum}: checkpointing at next completed minibatch", flush=True)


def install_signal_handlers():
    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)


def run_id(seed, method):
    return f"{seed}_{method}"


def training_plan(data, cfg, seed, epoch):
    rng = cfg["rng"]
    return make_epoch_plan(data, split="train", seed=seed, epoch=epoch,
                           batch_size=cfg["training"]["batch_size"],
                           order_seed=rng["minibatch_base"] + seed,
                           aug_seed=rng["augmentation_base"] + seed,
                           cue_seed=rng["cue_base"] + seed)


def clean_plan(data, cfg, split="dev"):
    return make_epoch_plan(data, split=split, seed=cfg["rng"]["probe"],
                           batch_size=128, cue_mode="none", augment=False, shuffle=False)


def initialize(seed, method, cfg, device):
    deep = method.startswith("DEEP_FROM_START")
    model = DynamicCifarResNet(base_seed=cfg["rng"]["initialization_base"] + seed,
                              growth_seed=cfg["rng"]["insertion_base"] + seed,
                              active_depths=(2, 2, 2, 2) if deep else (1, 1, 1, 1),
                              num_classes=100, zero_init_inserted=method != "DEEP_FROM_START_RANDOM").to(device)
    recipe = cfg["training"]
    optimizer = torch.optim.SGD(model.parameters(), lr=recipe["lr"],
                                momentum=recipe["momentum"], nesterov=recipe["nesterov"],
                                weight_decay=recipe["weight_decay"], foreach=False)
    state = {"seed": seed, "method": method, "epoch": 0, "step": 0,
             "epoch_state": None, "boundary_processed": 0, "tail_start": None,
             "monitor": GrowthMonitor().state_dict(), "growth_events": [],
             "history": [], "snapshots": [], "birth_updates": {n: 0 for n, _ in model.named_parameters()},
             "wall_seconds": 0.0, "cpu_seconds": 0.0, "status": "RUNNING",
             "resumed": False, "shared_prefix": None}
    return model, optimizer, state


def checkpoint_path(state):
    return ROOT / "checkpoints" / run_id(state["seed"], state["method"]) / "latest.pt"


def save_run(model, optimizer, state, cfg_hash, manifest):
    payload = make_checkpoint(model, optimizer)
    payload.update({"training": copy.deepcopy(state), "config_hash": cfg_hash,
                    "torch_cpu_rng": torch.get_rng_state(), "backend": str(next(model.parameters()).device),
                    "torch_mps_rng": torch.mps.get_rng_state() if next(model.parameters()).device.type == "mps" else None})
    path = checkpoint_path(state)
    save_torch(path, payload)
    row = {**copy.deepcopy(state), "architecture": list(model.active_depths),
           "checkpoint": str(path.relative_to(ROOT)), "checkpoint_sha256": digest(path),
           "updated_at": now(), "optimizer_group_sizes": [len(g["params"]) for g in optimizer.param_groups]}
    # The full intended epoch plan is checkpointed; keep manifest compact.
    if row["epoch_state"]:
        row["epoch_state"] = {k: v for k, v in row["epoch_state"].items() if k != "plan"}
    manifest["runs"][run_id(state["seed"], state["method"])] = row
    manifest["updated_at"] = now()
    write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)


def restore_run(path, cfg_hash, device):
    payload = torch.load(path, map_location="cpu", weights_only=False)
    if payload["config_hash"] != cfg_hash:
        raise ValueError("Checkpoint protocol hash mismatch")
    if not same_backend(payload["backend"], device):
        raise ValueError("Resume backend differs from locked run backend")
    model, optimizer = load_checkpoint(payload, device=device)
    state = payload["training"]
    state["resumed"] = True
    torch.set_rng_state(payload["torch_cpu_rng"])
    if device.type == "mps" and payload["torch_mps_rng"] is not None:
        torch.mps.set_rng_state(payload["torch_mps_rng"])
    return model, optimizer, state


def same_backend(saved, requested):
    saved, requested = torch.device(saved), torch.device(requested)
    if saved.type != requested.type:
        return False
    # PyTorch renders actual MPS tensors as mps:0; CLI torch.device('mps')
    # has index=None. Both identify the single MPS backend, not a device change.
    if saved.type in ("cpu", "mps"):
        return saved.index in (None, 0) and requested.index in (None, 0)
    return saved == requested


def snapshot(model, state, label, cfg_hash):
    path = ROOT / "checkpoints" / run_id(state["seed"], state["method"]) / f"{label}.pt"
    save_torch(path, {"architecture": model.architecture_config(), "model_state": model.state_dict(),
                     "config_hash": cfg_hash, "seed": state["seed"], "method": state["method"],
                     "epoch": state["epoch"], "step": state["step"], "label": label})
    entry = {"label": label, "epoch": state["epoch"], "path": str(path.relative_to(ROOT)),
             "sha256": digest(path)}
    state["snapshots"] = [x for x in state["snapshots"] if x["label"] != label] + [entry]
    return entry


@torch.no_grad()
def evaluate_clean(model, data, plan, device):
    was_training = model.training
    model.eval()
    total_loss, correct, count = 0., 0, 0
    for batch in iter_batches(data, plan, device=device):
        logits = model(batch.images)
        loss = F.cross_entropy(logits, batch.targets, reduction="sum")
        if not torch.isfinite(loss).item():
            raise FloatingPointError("Nonfinite development loss")
        total_loss += loss.item()
        correct += (logits.argmax(1) == batch.targets).sum().item()
        count += len(batch.targets)
    model.train(was_training)
    return {"loss": total_loss / count, "accuracy": correct / count}


def param_group(name):
    if name.startswith("layer"):
        parts = name.split(".")
        return f"stage{parts[0][-1]}.block{parts[1]}"
    return "head" if name.startswith("fc.") else "stem"


def norm_stats(model, before, state):
    groups = {}
    for name, parameter in model.named_parameters():
        group = groups.setdefault(param_group(name), {"parameter_sq": 0., "gradient_sq": 0.,
                                                     "update_sq": 0., "age_updates": state["step"] - state["birth_updates"][name]})
        p = parameter.detach()
        group["parameter_sq"] += p.square().sum().item()
        if parameter.grad is not None:
            if not torch.isfinite(parameter.grad).all().item():
                raise FloatingPointError(f"Nonfinite gradient: {name}")
            group["gradient_sq"] += parameter.grad.square().sum().item()
        group["update_sq"] += (p - before[name]).square().sum().item()
    for group in groups.values():
        for key in ("parameter", "gradient", "update"):
            group[key + "_l2"] = math.sqrt(group.pop(key + "_sq"))
    return groups


def activation_stats(model, fixed_batch):
    with model.diagnostics(training=False) as capture:
        model(fixed_batch)
    values = {}
    for kind, features in capture.items():
        for name, feature in features.items():
            values[f"{kind}/{name}"] = {"mean": feature.mean().item(),
                "std": feature.std(unbiased=False).item(), "zero_fraction": (feature == 0).float().mean().item(),
                "l2": feature.norm().item(), "numel": feature.numel()}
    return values


def insert_checked(model, optimizer, stage, fixed_batch, cfg):
    old = optimizer_state_dict_by_name(model, optimizer)
    old_parameters = {name: parameter.detach().clone() for name, parameter in model.named_parameters()}
    old_ids = {name: id(parameter) for name, parameter in model.named_parameters()}
    with model.diagnostics(training=False) as capture_before:
        logits_before = model(fixed_batch).clone()
    model.grow(stage, optimizer)
    with model.diagnostics(training=False) as capture_after:
        logits_after = model(fixed_batch).clone()
    tol = cfg["technical"]
    torch.testing.assert_close(logits_before, logits_after, atol=tol["identity_atol"], rtol=tol["identity_rtol"])
    feature_differences = {}
    for name, tensor in capture_before["activations"].items():
        other = capture_after["activations"][name]
        torch.testing.assert_close(tensor, other, atol=tol["identity_atol"], rtol=tol["identity_rtol"])
        feature_differences[name] = (tensor - other).abs().max().item()
    for name, parameter in model.named_parameters():
        if name in old_parameters:
            assert id(parameter) == old_ids[name]
            assert torch.equal(parameter.detach(), old_parameters[name])
    after = optimizer_state_dict_by_name(model, optimizer)
    for name, contents in old["state"].items():
        for key, value in contents.items():
            if isinstance(value, torch.Tensor):
                assert torch.equal(value, after["state"][name][key])
            else:
                assert value == after["state"][name][key]
    new_names = set(dict(model.named_parameters())) - set(old_parameters)
    assert all(name not in after["state"] for name in new_names)
    residual_norm = capture_after["residuals"][f"stage{stage}.block1"].norm().item()
    assert residual_norm == 0.0
    return {"stage": stage, "max_logit_delta": (logits_before - logits_after).abs().max().item(),
            "feature_deltas": feature_differences, "new_residual_l2": residual_norm,
            "old_parameters_unchanged": True, "old_optimizer_state_unchanged": True,
            "new_state_empty": True, "old_state_parameter_count": len(old["state"]),
            "new_parameter_names": sorted(new_names),
            "optimizer_groups_after": [{"lr": g["lr"], "names": g["params"]} for g in after["param_groups"]]}


def train_epoch(model, optimizer, state, data, cfg, cfg_hash, manifest, device, dev_plan, fixed_batch):
    epoch = state["epoch"] + 1
    intended = training_plan(data, cfg, state["seed"], epoch)
    if state["epoch_state"] is None:
        state["epoch_state"] = {"plan": intended.state_dict(), "next_batch": 0,
                                "loss_sum": 0., "correct": 0, "count": 0,
                                "seconds": 0., "cpu_seconds": 0., "diagnostics": None}
    current = state["epoch_state"]
    plan = EpochPlan.from_state_dict(current["plan"])
    assert json_digest(intended.state_dict()) == json_digest(plan.state_dict())
    lr = learning_rate(epoch, state["tail_start"], cfg)
    for group in optimizer.param_groups:
        group["lr"] = lr
    model.train()
    sync(device)
    started, cpu_started = time.perf_counter(), time.process_time()
    segment_step = state["step"]
    iterator = iter_batches(data, plan, device=device, next_batch=current["next_batch"])

    def account_segment():
        nonlocal started, cpu_started, segment_step
        sync(device)
        elapsed, cpu_elapsed = time.perf_counter() - started, time.process_time() - cpu_started
        state["wall_seconds"] += elapsed
        state["cpu_seconds"] += cpu_elapsed
        current["seconds"] += elapsed
        current["cpu_seconds"] += cpu_elapsed
        ledger("training_segment", elapsed, cpu_elapsed, run_id=run_id(state["seed"], state["method"]),
               epoch=epoch, from_step=segment_step, to_step=state["step"], backend=str(device))
        started, cpu_started, segment_step = time.perf_counter(), time.process_time(), state["step"]

    for batch in iterator:
        diagnostic = batch.batch_index == 0 and (epoch == 1 or epoch % cfg["training"]["diagnostics_every_epochs"] == 0)
        before = {n: p.detach().clone() for n, p in model.named_parameters()} if diagnostic else None
        optimizer.zero_grad(set_to_none=True)
        logits = model(batch.images)
        loss = F.cross_entropy(logits, batch.targets)
        if not torch.isfinite(loss).item():
            raise FloatingPointError(f"Nonfinite training loss at {state['method']} seed{state['seed']} epoch{epoch}")
        loss.backward()
        optimizer.step()
        state["step"] += 1
        current["next_batch"] = iterator.next_batch
        current["loss_sum"] += loss.item() * len(batch.targets)
        current["correct"] += (logits.detach().argmax(1) == batch.targets).sum().item()
        current["count"] += len(batch.targets)
        if diagnostic:
            current["diagnostics"] = {"parameters": norm_stats(model, before, state),
                                      "activations": activation_stats(model, fixed_batch)}
            del before
        if current["next_batch"] % cfg["training"]["checkpoint_every_batches"] == 0 or STOP_REQUESTED:
            account_segment()
            save_run(model, optimizer, state, cfg_hash, manifest)
            if STOP_REQUESTED:
                raise TrainingInterrupted("Requested interruption; latest minibatch checkpoint saved")
    dev = evaluate_clean(model, data, dev_plan, device)
    account_segment()
    record = {"epoch": epoch, "step": state["step"], "lr": lr, "architecture": list(model.active_depths),
              "train_loss": current["loss_sum"] / current["count"],
              "train_accuracy": current["correct"] / current["count"],
              "dev_loss": dev["loss"], "dev_accuracy": dev["accuracy"],
              "seconds": current["seconds"], "cpu_seconds": current["cpu_seconds"],
              "block_epochs": sum(model.active_depths), "diagnostics": current["diagnostics"],
              "plan_hash": json_digest(plan.state_dict()),
              "cue_correct_fraction": float(np.mean(plan.cue_ids == data.coarse_labels[plan.indices])),
              "examples": current["count"]}
    state["history"].append(record)
    state["epoch"] = epoch
    state["epoch_state"] = None
    print(f"{now()} {run_id(state['seed'],state['method'])} epoch={epoch} depth={list(model.active_depths)} "
          f"train_loss={record['train_loss']:.4f} clean_dev_loss={dev['loss']:.4f} clean_dev_acc={dev['accuracy']:.4f} "
          f"lr={lr:.5g} epoch_s={record['seconds']:.1f}", flush=True)


def progressive_boundary(model, optimizer, state, data, cfg, cfg_hash, manifest, device, dev_plan, fixed_batch):
    if state["boundary_processed"] >= state["epoch"]:
        return
    monitor = GrowthMonitor(**state["monitor"])
    event = monitor.observe(state["epoch"], state["history"][-1]["dev_loss"], cfg)
    if event is not None:
        if event["stage"] == 1:
            prefix = ROOT / "checkpoints" / f"{state['seed']}_SHARED_PREFIX.pt"
            snapshot(model, state, "shared_first_plateau", cfg_hash)
            payload = make_checkpoint(model, optimizer)
            payload.update({"training": copy.deepcopy(state), "config_hash": cfg_hash,
                            "backend": str(device), "torch_cpu_rng": torch.get_rng_state(),
                            "torch_mps_rng": torch.mps.get_rng_state() if device.type == "mps" else None,
                            "first_trigger": event})
            save_torch(prefix, payload)
            state["shared_prefix"] = {"path": str(prefix.relative_to(ROOT)), "sha256": digest(prefix)}
        event["insertion"] = insert_checked(model, optimizer, event["stage"], fixed_batch, cfg)
        for name in event["insertion"]["new_parameter_names"]:
            state["birth_updates"][name] = state["step"]
        post = evaluate_clean(model, data, dev_plan, device)
        event["dev_loss_after"] = post["loss"]
        assert math.isclose(event["dev_loss_before"], post["loss"], abs_tol=cfg["technical"]["identity_atol"], rel_tol=cfg["technical"]["identity_rtol"])
        monitor.inserted(state["epoch"], post["loss"])
        state["growth_events"].append(event)
        snapshot(model, state, f"growth_{event['stage']}", cfg_hash)
        print(f"GROWTH seed={state['seed']} epoch={state['epoch']} stage={event['stage']} forced={event['forced_growth']}", flush=True)
        if monitor.events == 4:
            state["tail_start"] = state["epoch"]
            snapshot(model, state, "full_depth", cfg_hash)
    state["monitor"] = monitor.state_dict()
    state["boundary_processed"] = state["epoch"]


def branch(seed, method, cfg, cfg_hash, device, tail_start, fixed_batch, data, dev_plan):
    prefix_path = ROOT / "checkpoints" / f"{seed}_SHARED_PREFIX.pt"
    model, optimizer, state = restore_run(prefix_path, cfg_hash, device)
    state["method"] = method
    state["resumed"] = False
    state["tail_start"] = tail_start
    state["shared_prefix"] = {"path": str(prefix_path.relative_to(ROOT)), "sha256": digest(prefix_path)}
    state["shared_prefix_wall_seconds"] = state["wall_seconds"]
    state["wall_seconds"] = state["cpu_seconds"] = 0.
    state["boundary_processed"] = state["epoch"]
    state["growth_events"] = []
    state["snapshots"] = [x for x in state["snapshots"] if x["label"] == "shared_first_plateau"]
    if method == "ONE_SHOT_P5":
        original = torch.load(prefix_path, map_location="cpu", weights_only=False)
        event = {**original["first_trigger"], "stages": [1, 2, 3, 4], "insertions": []}
        for stage in range(1, 5):
            insertion = insert_checked(model, optimizer, stage, fixed_batch, cfg)
            event["insertions"].append(insertion)
            for name in insertion["new_parameter_names"]:
                state["birth_updates"][name] = state["step"]
        event["dev_loss_after"] = evaluate_clean(model, data, dev_plan, device)["loss"]
        state["growth_events"].append(event)
        snapshot(model, state, "one_shot_insertion", cfg_hash)
    return model, optimizer, state


def run_experiment(cfg, manifest, data, device):
    cfg_hash = manifest["config_hash"]
    dev_plan = clean_plan(data, cfg)
    fixed_batch = next(iter_batches(data, dev_plan, device=device)).images[:16]
    for seed in cfg["seeds"]:
        for method in METHODS:
            key = run_id(seed, method)
            if manifest["runs"][key]["status"] == "COMPLETE":
                continue
            path = ROOT / "checkpoints" / key / "latest.pt"
            if path.exists():
                model, optimizer, state = restore_run(path, cfg_hash, device)
            elif method in ("ONE_SHOT_P5", "SHALLOW_CONTINUE"):
                tail_start = manifest["runs"][run_id(seed, "PROGRESSIVE_P5")]["tail_start"]
                model, optimizer, state = branch(seed, method, cfg, cfg_hash, device, tail_start, fixed_batch, data, dev_plan)
            else:
                model, optimizer, state = initialize(seed, method, cfg, device)
                if method != "PROGRESSIVE_P5":
                    state["tail_start"] = manifest["runs"][run_id(seed, "PROGRESSIVE_P5")]["tail_start"]
            state["status"] = "RUNNING"
            save_run(model, optimizer, state, cfg_hash, manifest)
            while True:
                if method == "PROGRESSIVE_P5":
                    progressive_boundary(model, optimizer, state, data, cfg, cfg_hash, manifest, device, dev_plan, fixed_batch)
                else:
                    state["boundary_processed"] = state["epoch"]
                if state["tail_start"] is not None and state["epoch"] >= state["tail_start"] + cfg["training"]["tail_epochs"]:
                    break
                if state["tail_start"] is not None and state["epoch"] == state["tail_start"]:
                    snapshot(model, state, "common_tail_start", cfg_hash)
                save_run(model, optimizer, state, cfg_hash, manifest)
                train_epoch(model, optimizer, state, data, cfg, cfg_hash, manifest, device, dev_plan, fixed_batch)
            snapshot(model, state, "final_tail", cfg_hash)
            state["status"] = "COMPLETE"
            save_run(model, optimizer, state, cfg_hash, manifest)
            del model, optimizer, state
            if device.type == "mps":
                torch.mps.empty_cache()
    manifest["status"] = "TRAINING_COMPLETE"
    manifest["training_completed_at"] = now()
    write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)
