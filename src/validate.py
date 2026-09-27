"""Correctness and timing only. No development accuracy selection."""
import copy
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F

from common import ROOT, digest, write_json, json_digest, sync, ledger
from data import DataStore, load_training_data, make_epoch_plan, iter_batches, get_batch
from model import make_checkpoint, load_checkpoint
from train import initialize, training_plan, clean_plan, insert_checked


def prepare(cfg):
    DataStore(ROOT, cfg)._validate_config()
    data = load_training_data(ROOT / "data/raw", split_seed=cfg["rng"]["split"], probe_seed=cfg["rng"]["probe"])
    files = {}
    for split, indices in data.splits.items():
        path = ROOT / "config" / f"{split}_indices.json"
        payload = {"official_source": "train", "indices": indices.tolist(), "count": len(indices)}
        if path.exists():
            assert json.loads(path.read_text()) == payload
        else:
            write_json(path, payload)
        files[split] = {"path": str(path.relative_to(ROOT)), "sha256": digest(path)}
    test_path = ROOT / "config/test_indices.json"
    if not test_path.exists():
        write_json(test_path, {"official_source": "test", "indices": list(range(10000)),
                              "note": "membership declared without reading test payload"})
    files["test"] = {"path": str(test_path.relative_to(ROOT)), "sha256": digest(test_path)}
    pixels = {}
    duplicates = []
    for split, indices in data.splits.items():
        for index in indices:
            h = hashlib.sha256(data.images[index].tobytes()).hexdigest()
            if h in pixels:
                duplicates.append({"first": pixels[h], "second": [split, int(index)]})
            else:
                pixels[h] = [split, int(index)]
    mapping = [int(data.coarse_labels[data.fine_labels == label][0]) for label in range(100)]
    assert np.all(np.bincount(mapping) == 5)
    audit = {"data_fingerprint": data.fingerprint, "splits": files,
             "class_counts": {split: np.bincount(data.fine_labels[idx], minlength=100).tolist() for split, idx in data.splits.items()},
             "fine_to_coarse": mapping, "exact_pixel_duplicates": duplicates,
             "test_payload_present": (ROOT / "data/raw/cifar-100-python/test").exists(),
             "provenance": data.provenance, "cue_statistics": []}
    for seed in cfg["seeds"]:
        plan = training_plan(data, cfg, seed, 1)
        correct = plan.cue_ids == data.coarse_labels[plan.indices]
        audit["cue_statistics"].append({"seed": seed, "epoch": 1, "plan_hash": plan.hash,
                                        "correct_fraction": float(correct.mean()),
                                        "cue_counts": np.bincount(plan.cue_ids, minlength=20).tolist()})
        assert abs(correct.mean() - .9) < .02
    aligned = make_epoch_plan(data, split="dev", cue_mode="aligned", batch_size=128)
    wrong = make_epoch_plan(data, split="dev", cue_mode="wrong", batch_size=128)
    a, w = get_batch(data, aligned, 0), get_batch(data, wrong, 0)
    delta = (a.images - w.images).abs()
    delta[:, :, :4, :4] = 0
    audit["outside_patch_max_abs_delta"] = delta.max().item()
    assert audit["outside_patch_max_abs_delta"] == 0.
    assert torch.equal(a.fine_labels, w.fine_labels) and torch.equal(a.indices, w.indices)
    write_json(ROOT / "outputs/data_audit.json", audit)
    return data, audit


def contact_sheet(data, cfg):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(5, 3, figsize=(6, 9))
    plans = [make_epoch_plan(data, split="dev", cue_mode=mode) for mode in ("none", "aligned", "wrong")]
    batches = [get_batch(data, plan, 0) for plan in plans]
    mean, std = [np.array(cfg["data"]["normalization"][key]) for key in ("mean", "std")]
    for row in range(5):
        index = row * 20
        for column, batch in enumerate(batches):
            pixels = batch.images[index].numpy().transpose(1, 2, 0) * std + mean
            axes[row, column].imshow(np.clip(pixels, 0, 1), interpolation="nearest")
            axes[row, column].set_title(f"{('CLEAN','ALIGNED','WRONG')[column]} | fine={batch.fine_labels[index].item()}\ncoarse={batch.coarse_labels[index].item()}, cue={batch.cue_ids[index].item()}", fontsize=8)
            axes[row, column].axis("off")
    fig.suptitle("Development images; fixed counterfactual 4x4 patch", fontsize=10)
    fig.tight_layout()
    fig.savefig(ROOT / "figures/task_counterfactual.png", dpi=150)
    plt.close(fig)


def smoke(cfg, data, device):
    start, cpu_start = time.perf_counter(), time.process_time()
    run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(Path(__file__).resolve().parents[1] / "tests"), "-v"],
                         cwd=ROOT, capture_output=True, text=True)
    (ROOT / "outputs/unit_tests.txt").write_text(run.stdout + run.stderr)
    if run.returncode:
        raise AssertionError(run.stdout + run.stderr)
    results = {"unit_tests": run.stderr, "backend": str(device), "insertions": []}
    plan = training_plan(data, cfg, 907, 1)
    batch = get_batch(data, plan, 0, device=device)
    x, y = batch.images[:8], batch.fine_labels[:8]
    model, optimizer, _ = initialize(907, "PROGRESSIVE_P5", cfg, device)
    optimizer.zero_grad(set_to_none=True)
    F.cross_entropy(model(x), y).backward()
    optimizer.step()
    plan_before = plan.hash
    for stage in range(1, 5):
        results["insertions"].append(insert_checked(model, optimizer, stage, x, cfg))
    assert plan_before == training_plan(data, cfg, 907, 1).hash
    results["depth_does_not_perturb_epoch_plan"] = True
    checkpoint = make_checkpoint(model, optimizer)
    restored, other_optimizer = load_checkpoint(checkpoint, device=device)
    for net, opt in ((model, optimizer), (restored, other_optimizer)):
        opt.zero_grad(set_to_none=True)
        F.cross_entropy(net(x), y).backward()
        opt.step()
    results["accelerator_resume_max_parameter_delta"] = max((a - b).abs().max().item() for a, b in zip(model.parameters(), restored.parameters()))
    results["accelerator_resume_not_promised_bitwise"] = True
    results["passed"] = True
    sync(device)
    ledger("smoke_tests", time.perf_counter() - start, time.process_time() - cpu_start, backend=str(device))
    write_json(ROOT / "outputs/technical_tests.json", results)
    return results


def profile(cfg, data, device):
    results = {"backend": str(device), "batch_size": 128, "runs": {}}
    plan = training_plan(data, cfg, 907, 1)
    for method in ("SHALLOW_CONTINUE", "DEEP_FROM_START_RANDOM"):
        model, optimizer, _ = initialize(907, method, cfg, device)
        iterator = iter_batches(data, plan, device=device)
        for _ in range(cfg["technical"]["profile_warmup_steps"]):
            batch = next(iterator)
            optimizer.zero_grad(set_to_none=True)
            F.cross_entropy(model(batch.images), batch.targets).backward()
            optimizer.step()
        sync(device)
        start, cpu_start = time.perf_counter(), time.process_time()
        for _ in range(cfg["technical"]["profile_measured_steps"]):
            batch = next(iterator)
            optimizer.zero_grad(set_to_none=True)
            F.cross_entropy(model(batch.images), batch.targets).backward()
            optimizer.step()
        sync(device)
        seconds, cpu_seconds = time.perf_counter() - start, time.process_time() - cpu_start
        model.eval()
        eval_start = time.perf_counter()
        with torch.no_grad():
            for _ in range(3):
                model(batch.images)
        sync(device)
        eval_step = (time.perf_counter() - eval_start) / 3
        step = seconds / cfg["technical"]["profile_measured_steps"]
        epoch = math.ceil(42500 / 128) * step + math.ceil(5000 / 128) * eval_step
        # MACs from observed convolution shapes, assuming a forward multiply-add=2 FLOPs.
        macs = []
        def hook(module, inputs, output):
            macs.append(output[0].numel() * (module.in_channels // module.groups) * math.prod(module.kernel_size))
        handles = [m.register_forward_hook(hook) for m in model.modules() if isinstance(m, torch.nn.Conv2d)]
        with torch.no_grad():
            model(batch.images[:1])
        for handle in handles:
            handle.remove()
        results["runs"][method] = {"step_seconds": step, "eval_batch_seconds": eval_step,
            "projected_epoch_seconds": epoch, "measured_seconds": seconds,
            "cpu_seconds": cpu_seconds, "forward_conv_flops_per_image": 2 * sum(macs),
            "training_conv_flops_per_image_approx": 6 * sum(macs),
            "parameters": sum(p.numel() for p in model.parameters())}
        ledger("profile", seconds, cpu_seconds, method=method, backend=str(device))
        print(json.dumps({method: results["runs"][method]}), flush=True)
        del model, optimizer
        if device.type == "mps":
            torch.mps.empty_cache()
    seconds = results["runs"]["DEEP_FROM_START_RANDOM"]["projected_epoch_seconds"]
    results["conservative_all25_wall_hours_range"] = [25 * 105 * seconds / 3600, 25 * 280 * seconds / 3600]
    results["projection_note"] = "Full-depth epoch time used for all arms; growth25..200 + fixed80 tail; probe/report and thermal throttling extra; not measured final runtime."
    write_json(ROOT / "outputs/profile.json", results)
    return results
