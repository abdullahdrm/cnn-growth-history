"""Final test access is possible only after all locked training endpoints exist."""
import hashlib
import itertools
import time
from pathlib import Path

import numpy as np
import torch

from common import ROOT, METHODS, digest, json_digest, read_json, write_json, ledger, now, sync
from data import DataStore
from metrics import (evaluate_behavior, collect_probe_snapshot, compare_probe_snapshots,
                     signed_filter_hungarian)
from model import DynamicCifarResNet


def load_snapshot(entry, cfg_hash, device):
    path = ROOT / entry["path"]
    if digest(path) != entry["sha256"]:
        raise ValueError(f"Snapshot checksum mismatch: {path}")
    payload = torch.load(path, map_location="cpu", weights_only=False)
    if payload["config_hash"] != cfg_hash:
        raise ValueError("Snapshot protocol hash mismatch")
    model = DynamicCifarResNet(**payload["architecture"])
    model.load_state_dict(payload["model_state"], strict=True)
    return model.to(device).eval(), payload


def weights_digest(payload):
    h = hashlib.sha256()
    for name, value in sorted(payload["model_state"].items()):
        h.update(name.encode())
        h.update(value.numpy().tobytes())
    return h.hexdigest()


def figure_filters(arrays):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    a, b, order = arrays["left"], arrays["right"], arrays["assignment"]
    fig, axes = plt.subplots(2, 8, figsize=(10, 3))
    scale = max(np.abs(a).max(), np.abs(b).max())
    for col in range(8):
        for row, weights in enumerate((a[col], b[order[col]])):
            axes[row, col].imshow(np.clip(weights.transpose(1, 2, 0) / (2 * scale) + .5, 0, 1), interpolation="nearest")
            axes[row, col].axis("off")
            axes[row, col].set_title(f"{('P','O')[row]} filter {col if row == 0 else order[col]}", fontsize=8)
    fig.suptitle("Seed 11 stem kernels; signed-cosine matching; common color scale", fontsize=10)
    fig.tight_layout()
    fig.savefig(ROOT / "figures/stem_matched_filters.png", dpi=150)
    plt.close(fig)


def finalize(cfg, manifest, training_data, device):
    if not all(row["status"] == "COMPLETE" for row in manifest["runs"].values()) or len(manifest["runs"]) != 25:
        raise RuntimeError("Final test remains sealed: all25 training runs must be COMPLETE")
    for key, row in manifest["runs"].items():
        if row["epoch"] != row["tail_start"] + cfg["training"]["tail_epochs"]:
            raise ValueError(f"Wrong locked training endpoint: {key}")
        expected = [1, 1, 1, 1] if row["method"] == "SHALLOW_CONTINUE" else [2, 2, 2, 2]
        assert row["architecture"] == expected
        if digest(ROOT / row["checkpoint"]) != row["checkpoint_sha256"]:
            raise ValueError(f"Final checkpoint checksum mismatch: {key}")
    # Across all methods, same-seed global epochs must carry identical data plans.
    for seed in cfg["seeds"]:
        histories = [manifest["runs"][f"{seed}_{m}"]["history"] for m in METHODS]
        for epoch_rows in zip(*histories, strict=True):
            assert len({r["plan_hash"] for r in epoch_rows}) == 1
    manifest["status"] = "FINALIZING"
    manifest.setdefault("final_evaluation_opened_at", now())
    write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)
    store = DataStore(ROOT, cfg).prepare()
    store.load_test(all_train_complete=True, completion_evidence={"completed_runs": list(manifest["runs"].values())})
    fine_to_coarse = np.asarray(read_json(ROOT / "outputs/data_audit.json")["fine_to_coarse"])
    evaluations = read_json(ROOT / "outputs/evaluations.json")
    test_plans = {condition: store.make_eval_plan("test", condition=condition) for condition in ("CLEAN", "ALIGNED", "INDEPENDENT", "WRONG")}
    for condition, plan in test_plans.items():
        path = ROOT / "config" / f"test_{condition}_plan.json"
        if path.exists():
            assert read_json(path) == plan.state_dict()
        else:
            write_json(path, plan.state_dict())
    test_metadata = {"opened_after_all_training": True, "opened_at": manifest["final_evaluation_opened_at"],
                     "training_completed_at": manifest.get("training_completed_at"),
                     "data_fingerprint": store._dataset("test").fingerprint,
                     "plan_hashes": {k: v.hash for k, v in test_plans.items()},
                     "independent_cue_correct_fraction": float(np.mean(test_plans["INDEPENDENT"].cue_ids == store.test.coarse_labels))}
    for a, w in zip(store.batches(test_plans["ALIGNED"]), store.batches(test_plans["WRONG"]), strict=True):
        outside = (a.images - w.images).abs()
        outside[:, :, :4, :4] = 0
        assert outside.max().item() == 0
        assert torch.equal(a.fine_labels, w.fine_labels) and torch.equal(a.indices, w.indices)
    test_metadata["outside_patch_max_delta"] = 0.
    write_json(ROOT / "outputs/final_test_audit.json", test_metadata)
    stems = {}
    for key, row in manifest["runs"].items():
        final_entry = next(x for x in row["snapshots"] if x["label"] == "final_tail")
        model, payload = load_snapshot(final_entry, manifest["config_hash"], device)
        stems[key] = model.conv1.weight.detach().cpu().numpy().copy()
        if key not in evaluations:
            began, cpu_began = time.perf_counter(), time.process_time()
            batches = {c: (lambda p=p: store.batches(p)) for c, p in test_plans.items()}
            measured = evaluate_behavior(model, batches, fine_to_coarse,
                                          ROOT / "outputs/predictions" / key, device=device)
            evaluations[key] = {"seed": row["seed"], "method": row["method"],
                                **{k: v for k, v in measured.items() if k != "conditions"},
                                **measured["conditions"], "checkpoint_sha256": final_entry["sha256"]}
            write_json(ROOT / "outputs/evaluations.json", evaluations)
            sync(device)
            ledger("final_behavior", time.perf_counter() - began, time.process_time() - cpu_began, run_id=key)
            print(f"FINAL_EVAL {key} clean={measured['conditions']['CLEAN']['accuracy']:.4f}", flush=True)
        del model, payload
    np.savez_compressed(ROOT / "outputs/stem_filters.npz", **stems)
    p, o = stems["11_PROGRESSIVE_P5"], stems["11_ONE_SHOT_P5"]
    matching = signed_filter_hungarian(p, o)
    if not matching["degenerate"]:
        display = {"left": p, "right": o, "assignment": np.asarray(matching["assign_cols"])}
        np.savez_compressed(ROOT / "outputs/filter_display_arrays.npz", **display)
        figure_filters(display)

    # Weight-identical shared/full-depth aliases reuse a single exact probe cache.
    probe_plan = store.make_eval_plan("probe", condition="CLEAN")
    factory = lambda: store.batches(probe_plan)
    snapshot_index_path = ROOT / "outputs/probe_snapshot_index.json"
    index = read_json(snapshot_index_path) if snapshot_index_path.exists() else {}
    development_path = ROOT / "outputs/development_behavior.json"
    development = read_json(development_path) if development_path.exists() else {}
    dev_plans = {condition: store.make_eval_plan("development", condition=condition) for condition in test_plans}
    for key, row in manifest["runs"].items():
        for entry in row["snapshots"]:
            label = entry["label"]
            index_key = key + "/" + label
            needs_dev = label in ("common_tail_start", "final_tail")
            if index_key in index and (not needs_dev or index_key in development):
                continue
            model, payload = load_snapshot(entry, manifest["config_hash"], device)
            weight_hash = weights_digest(payload)
            probe_path = ROOT / "outputs/probe_grams" / weight_hash
            if (probe_path / "snapshot.json").exists():
                probe = read_json(probe_path / "snapshot.json")
            else:
                began, cpu_began = time.perf_counter(), time.process_time()
                probe = collect_probe_snapshot(model, factory, probe_path, device=device,
                                               expected_count=cfg["representations"]["probe_size"])
                ledger("probe_grams", time.perf_counter() - began, time.process_time() - cpu_began,
                       snapshot=index_key, weight_hash=weight_hash)
            index[index_key] = {"path": str(probe_path), "epoch": entry["epoch"],
                                "weight_hash": weight_hash, "checkpoint": entry}
            write_json(snapshot_index_path, index)
            if needs_dev and index_key not in development:
                measured = evaluate_behavior(model, {c: (lambda p=p: store.batches(p)) for c, p in dev_plans.items()},
                                              fine_to_coarse, ROOT / "outputs/development_predictions" / key / label, device=device)
                development[index_key] = {"epoch": entry["epoch"], **measured}
                write_json(development_path, development)
            del model, payload, probe
            if device.type == "mps":
                torch.mps.empty_cache()
            print(f"PROBE_COMPLETE {index_key}", flush=True)
    representations = {"pairs": [], "drift": [], "top_pc": [], "filters": []}
    for a, b in itertools.combinations(manifest["runs"], 2):
        ra, rb = manifest["runs"][a], manifest["runs"][b]
        if ra["seed"] != rb["seed"] and ra["method"] != rb["method"]:
            continue
        rows = compare_probe_snapshots(index[a + "/final_tail"]["path"], index[b + "/final_tail"]["path"], a=a, b=b)
        representations["pairs"].extend(rows)
        representations["filters"].append({"a": a, "b": b, **signed_filter_hungarian(stems[a], stems[b])})
    for key, row in manifest["runs"].items():
        if key + "/shared_first_plateau" not in index:
            continue
        baseline = index[key + "/shared_first_plateau"]["path"]
        for entry in row["snapshots"]:
            if entry["label"] == "shared_first_plateau":
                continue
            other = index[key + "/" + entry["label"]]["path"]
            drift = compare_probe_snapshots(baseline, other, a=key + "/shared_first_plateau", b=key + "/" + entry["label"])
            representations["drift"].extend({"run_id": key, "epoch": entry["epoch"], "label": entry["label"], **r} for r in drift)
    for key, entry in index.items():
        probe = read_json(Path(entry["path"]) / "snapshot.json")
        representations["top_pc"].extend({"snapshot": key, **r} for r in probe["representations"])
    write_json(ROOT / "outputs/representations.json", representations)
    manifest["status"] = "COMPLETE"
    manifest["completed_at"] = now()
    manifest["post_training_evidence"] = {"test_audit": "outputs/final_test_audit.json", "probe_index": str(snapshot_index_path.relative_to(ROOT)),
                                           "development_behavior": str(development_path.relative_to(ROOT))}
    write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)
    from analysis import build_report
    summary = build_report(ROOT)
    print(f"COMPLETE recommendation={summary['recommendation']}", flush=True)
