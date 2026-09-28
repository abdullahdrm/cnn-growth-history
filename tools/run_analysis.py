"""Recompute persistence diagnostics from immutable recorded artifacts; no training.

Requires numpy and scipy only. Paths in provenance are relative to --project-root.
This revision adds exploratory contrasts; it never modifies locked evaluations.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import pickle
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.special import logsumexp
from scipy.stats import t

SEEDS = [11, 22, 33, 44, 55]
P, O = "PROGRESSIVE_P5", "ONE_SHOT_P5"
ARMS = [P, O, "DEEP_FROM_START_RANDOM", "DEEP_FROM_START_ZERORES", "SHALLOW_CONTINUE"]
TIMES = ["common_tail_start", "final_tail"]
CONDITIONS = ["CLEAN", "ALIGNED", "INDEPENDENT", "WRONG"]
METRICS = ["S_true", "G_wrong", "wrong_superclass_attraction"]


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def stats(values, independent=True):
    a = np.asarray(values, dtype=float)
    s = {"n": len(a), "values": a.tolist(), "mean": float(a.mean()),
         "sd": float(a.std(ddof=1)), "min": float(a.min()), "max": float(a.max())}
    if independent:
        width = t.ppf(.975, len(a)-1) * s["sd"] / np.sqrt(len(a))
        s["descriptive_t95"] = [s["mean"]-width, s["mean"]+width]
    else:
        s["uncertainty_note"] = "Dependent model pairs: SD is a spread, not a standard error."
    return s


def functional_pair(pa, pb, targets):
    ca, cb = pa == targets, pb == targets
    both_wrong = ~ca & ~cb
    union_error = ~ca | ~cb
    out = {"n": len(targets), "disagreement": float(np.mean(pa != pb)),
           "both_correct": float(np.mean(ca & cb)),
           "a_correct_b_wrong": float(np.mean(ca & ~cb)),
           "b_correct_a_wrong": float(np.mean(cb & ~ca)),
           "both_wrong": float(np.mean(both_wrong)),
           "both_wrong_different_predictions": float(np.mean(both_wrong & (pa != pb))),
           "error_jaccard": float(both_wrong.sum()/union_error.sum()) if union_error.any() else None}
    assert abs(sum(out[k] for k in ["both_correct", "a_correct_b_wrong", "b_correct_a_wrong", "both_wrong"])-1) < 1e-12
    assert abs(out["disagreement"]-out["a_correct_b_wrong"]-out["b_correct_a_wrong"]-out["both_wrong_different_predictions"]) < 1e-12
    return out


def cka_distance(a, b):
    """Biased linear CKA on saved centered image-row Gram matrices."""
    assert a.shape == b.shape and a.ndim == 2 and a.shape[0] == a.shape[1]
    aa = bb = ab = 0.
    for i in range(0, len(a), 256):
        x, y = a[i:i+256], b[i:i+256]
        aa += float(np.einsum("ij,ij->", x, x))
        bb += float(np.einsum("ij,ij->", y, y))
        ab += float(np.einsum("ij,ij->", x, y))
    assert aa > 0 and bb > 0
    cka = ab/math.sqrt(aa)/math.sqrt(bb)
    assert -1e-12 <= cka <= 1+1e-12
    return float(1-np.clip(cka, 0, 1))


def model_pairs(include_unmatched=False):
    pairs = [("paired_PO", f"{s}_{P}", f"{s}_{O}") for s in SEEDS]
    for arm, label in [(P, "within_P"), (O, "within_O")]:
        pairs += [(label, f"{a}_{arm}", f"{b}_{arm}") for a, b in itertools.combinations(SEEDS, 2)]
    if include_unmatched:
        pairs += [("unmatched_PO", f"{a}_{P}", f"{b}_{O}") for a in SEEDS for b in SEEDS if a != b]
    return pairs


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project-root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    root, out = args.project_root.resolve(), args.output.resolve()
    assert out != root and out not in root.parents
    out.mkdir(parents=True, exist_ok=True)
    inputs = {}

    def source(rel):
        p = root / rel
        key = p.relative_to(root).as_posix()
        if key not in inputs:
            inputs[key] = {"sha256": digest(p), "bytes": p.stat().st_size}
        return p

    def read(rel):
        return json.loads(source(rel).read_text())

    def save(name, value):
        (out/name).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")

    def csvsave(name, rows):
        with (out/name).open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    config = read("config/final_locked_config.json")
    source("config/FINAL_PROTOCOL_LOCK_V1.md")
    source("FINAL_PROTOCOL.md")
    manifest = read("FINAL_RUN_MANIFEST.json")
    stored_dev = read("outputs/development_behavior.json")
    final = read("outputs/evaluations.json")
    rep = read("outputs/representations.json")
    index = read("outputs/probe_snapshot_index.json")
    assert config["seeds"] == SEEDS and manifest["status"] == "COMPLETE"
    assert len(manifest["runs"]) == 25 and all(r["status"] == "COMPLETE" for r in manifest["runs"].values())
    payloads = {}
    for name in ["train", "test"]:
        with source(f"data/raw/cifar-100-python/{name}").open("rb") as f:
            payloads[name] = pickle.load(f, encoding="bytes")
    mapping = np.full(100, -1, dtype=int)
    for fine, coarse in zip(payloads["train"][b"fine_labels"], payloads["train"][b"coarse_labels"]):
        assert mapping[fine] in (-1, coarse)
        mapping[fine] = coarse
    assert np.all(mapping >= 0)

    # All 25 runs, both prespecified development observations: independent
    # arithmetic from the saved probabilities/logits, not copied summary metrics.
    dev_rows, dev_values, errors = [], {}, []
    for seed in SEEDS:
        for arm in ARMS:
            for time in TIMES:
                run = f"{seed}_{arm}"
                stored = stored_dev[f"{run}/{time}"]
                row = {"seed": seed, "arm": arm, "time": time, "epoch": stored["epoch"]}
                probs, preds, ids, target = {}, {}, None, None
                for c in CONDITIONS:
                    with np.load(source(f"outputs/development_predictions/{run}/{time}/{c}.npz"), allow_pickle=False) as arr:
                        y, sample_ids, logits = arr["targets"], arr["sample_ids"], arr["logits"]
                        if ids is None:
                            ids, target = sample_ids.copy(), y.copy()
                        assert np.array_equal(ids, sample_ids) and np.array_equal(target, y)
                        lp = logits-logsumexp(logits, axis=1, keepdims=True)
                        probs[c] = np.exp(lp)
                        preds[c] = probs[c].argmax(axis=1)
                        errors.append(float(np.max(np.abs(probs[c]-arr["probabilities"]))))
                        assert np.array_equal(preds[c], arr["predictions"])
                        row[c+"_accuracy"] = float(np.mean(preds[c] == y))
                        row[c+"_cross_entropy"] = float(-lp[np.arange(len(y)), y].mean())
                        for field in ["accuracy", "cross_entropy"]:
                            errors.append(abs(row[c+"_"+field]-stored["conditions"][c][field]))
                assert len(target) == 5000 and len(np.unique(ids)) == len(ids)
                row["S_true"] = float(np.mean(np.abs(probs["ALIGNED"][np.arange(len(target)), target]-probs["WRONG"][np.arange(len(target)), target])))
                row["G_wrong"] = row["ALIGNED_accuracy"]-row["WRONG_accuracy"]
                row["wrong_superclass_attraction"] = float(np.mean(mapping[preds["WRONG"]] == (mapping[target]+1) % 20))
                for metric in METRICS:
                    errors.append(abs(row[metric]-stored[metric]))
                dev_rows.append(row)
                dev_values[run+"/"+time] = row
    assert max(errors) < 1e-12, max(errors)
    csvsave("development_metrics.csv", dev_rows)
    paired, temporal = [], {}
    for time in TIMES:
        for seed in SEEDS:
            a, b = [dev_values[f"{seed}_{arm}/{time}"] for arm in [P, O]]
            row = {"seed": seed, "time": time, "epoch": a["epoch"]}
            assert a["epoch"] == b["epoch"]
            for metric in METRICS:
                row[metric+"_signed"] = a[metric]-b[metric]
                row[metric+"_absolute"] = abs(row[metric+"_signed"])
            for c in CONDITIONS:
                row[c+"_accuracy_delta"] = a[c+"_accuracy"]-b[c+"_accuracy"]
            assert abs(row["G_wrong_signed"]-row["ALIGNED_accuracy_delta"]+row["WRONG_accuracy_delta"]) < 1e-12
            paired.append(row)
    csvsave("temporal_paired.csv", paired)
    for metric in METRICS:
        values = {time: np.array([r[metric+"_signed"] for r in paired if r["time"] == time]) for time in TIMES}
        a, b = values[TIMES[0]], values[TIMES[1]]
        temporal[metric] = {time: {"signed": stats(v), "absolute": stats(np.abs(v))} for time, v in values.items()}
        temporal[metric].update({"signed_change": stats(b-a), "absolute_change": stats(np.abs(b)-np.abs(a)),
            "seeds_decreased": [s for s, x, y in zip(SEEDS, a, b) if abs(y) < abs(x)],
            "leave_one_seed_out": [{"omitted_seed": s, "mean_signed_entry": float(np.delete(a,i).mean()),
                "mean_signed_final": float(np.delete(b,i).mean()), "mean_absolute_entry": float(np.abs(np.delete(a,i)).mean()),
                "mean_absolute_final": float(np.abs(np.delete(b,i)).mean())} for i,s in enumerate(SEEDS)]})
    save("temporal_summary.json", temporal)
    print("Development metrics recomputed; max error", max(errors), flush=True)

    # All contrasts use the same fixed clean probe images. Across-seed pairs are
    # phase-aligned, not global-epoch matched, and are dependent observations.
    geometry, geometry_summary, final_errors = [], {}, []
    for time in TIMES:
        grams, metas = {}, {}
        for seed in SEEDS:
            for arm in [P, O]:
                run = f"{seed}_{arm}"
                weight_hash = index[run+"/"+time]["weight_hash"]
                directory = f"outputs/probe_grams/{weight_hash}"
                meta = read(directory+"/snapshot.json")
                assert meta["status"] == "COMPLETE" and meta["n"] == 2500
                g = np.load(source(directory+"/stage2_spatial.npy"), mmap_mode="r", allow_pickle=False)
                assert g.dtype == np.float64 and g.shape == (2500, 2500)
                assert np.max(np.abs(g.mean(axis=1))) < 1e-8*max(1, np.abs(g).max())
                grams[run], metas[run] = g, meta
        for kind, a, b in model_pairs(True):
            for key in ["condition", "n", "sample_ids", "targets", "input_sha256"]:
                assert metas[a][key] == metas[b][key]
            d = cka_distance(grams[a], grams[b])
            geometry.append({"time": time, "kind": kind, "a": a, "b": b,
                "epoch_a": index[a+"/"+time]["epoch"], "epoch_b": index[b+"/"+time]["epoch"],
                "endpoint": "stage2", "layout": "spatial", "D": d, "CKA": 1-d})
            if time == "final_tail" and kind != "unmatched_PO":
                original = next(r["D"] for r in rep["pairs"] if {r["a"],r["b"]} == {a,b} and r["endpoint"] == "stage2" and r["layout"] == "spatial")
                final_errors.append(abs(d-original))
        geometry_summary[time] = {kind: stats([r["D"] for r in geometry if r["time"] == time and r["kind"] == kind], independent=kind=="paired_PO")
                                   for kind in ["paired_PO", "within_P", "within_O", "unmatched_PO"]}
        ref = .5*(geometry_summary[time]["within_P"]["mean"]+geometry_summary[time]["within_O"]["mean"])
        geometry_summary[time]["symmetric_reference"] = ref
        geometry_summary[time]["paired_minus_reference"] = geometry_summary[time]["paired_PO"]["mean"]-ref
        for g in grams.values():
            g._mmap.close()
    assert max(final_errors) < 1e-12
    ga, gb = [np.array(geometry_summary[time]["paired_PO"]["values"]) for time in TIMES]
    geometry_summary["paired_change"] = stats(gb-ga)
    geometry_summary["seeds_decreased"] = [s for s,x,y in zip(SEEDS,ga,gb) if y<x]
    csvsave("representation_pairs.csv", geometry)
    save("representation_summary.json", geometry_summary)
    print("Temporal geometry and same-phase seed context complete", flush=True)

    functional, functional_summary = [], {}
    for condition in ["CLEAN", "WRONG"]:
        arrays = {}
        for seed in SEEDS:
            for arm in [P,O]:
                run = f"{seed}_{arm}"
                with np.load(source(f"outputs/predictions/{run}/{condition}.npz"), allow_pickle=False) as arr:
                    arrays[run] = {k: arr[k].copy() for k in ["sample_ids", "targets", "predictions"]}
                    assert abs(float(np.mean(arr["predictions"]==arr["targets"]))-final[run][condition]["accuracy"]) < 1e-12
        for kind, a, b in model_pairs():
            aa, bb = arrays[a], arrays[b]
            assert np.array_equal(aa["sample_ids"],bb["sample_ids"]) and np.array_equal(aa["targets"],bb["targets"])
            functional.append({"condition":condition,"kind":kind,"a":a,"b":b,
                               **functional_pair(aa["predictions"],bb["predictions"],aa["targets"])})
        functional_summary[condition] = {}
        for kind in ["paired_PO","within_P","within_O"]:
            subset = [r for r in functional if r["condition"]==condition and r["kind"]==kind]
            functional_summary[condition][kind] = {k:stats([r[k] for r in subset],independent=kind=="paired_PO")
                for k in ["disagreement","both_correct","a_correct_b_wrong","b_correct_a_wrong","both_wrong","both_wrong_different_predictions","error_jaccard"]}
    csvsave("functional_pairs.csv",functional)
    save("functional_summary.json",functional_summary)

    history, exposure = [], []
    for seed in SEEDS:
        for arm in ARMS:
            run = manifest["runs"][f"{seed}_{arm}"]
            events = [e["epoch"] for e in run["growth_events"]]
            # All four blocks are born at the single O insertion event.
            births = events if arm==P else events*4 if arm==O else [0]*4 if arm in ARMS[2:4] else []
            for h in run["history"]:
                epoch = h["epoch"]
                ages = [max(0,epoch-birth) if epoch>=birth else None for birth in births]
                history.append({"seed":seed,"arm":arm,"global_epoch":epoch,"relative_epoch":epoch-run["tail_start"],
                    "CLEAN_dev_accuracy":h["dev_accuracy"],"CLEAN_dev_cross_entropy":h["dev_loss"],"learning_rate":h["lr"],
                    "trained_architecture":"-".join(map(str,h["architecture"])),"trained_blocks":sum(h["architecture"]),
                    "blocks_after_epoch":4+sum(epoch>=b for b in births),
                    **{f"added_stage{i+1}_age_epochs":ages[i] if i<len(ages) else None for i in range(4)}})
            exposure.append({"seed":seed,"arm":arm,"tail_entry_epoch":run["tail_start"],"final_epoch":run["epoch"],
                "growth_epochs":";".join(map(str,events)),"block_epochs":sum(sum(h["architecture"]) for h in run["history"]),
                "total_full_depth_epochs":run["epoch"]-max(births) if births else 0,
                "forced_growth_count":sum(e["forced_growth"] for e in run["growth_events"])})
    csvsave("optimization_history.csv",history)
    csvsave("growth_exposure.csv",exposure)

    # Exact, unaugmented pixel comparisons over every frozen split; do not repair.
    split_rows, buckets = {}, defaultdict(list)
    for split in ["train","dev","probe","test"]:
        specification = read(f"config/{split}_indices.json")
        ids = specification["indices"]
        source_name = specification["official_source"]
        data = payloads[source_name]
        assert len(ids)==len(set(ids))
        split_rows[split] = len(ids)
        for i in ids:
            pixels = np.asarray(data[b"data"][i],dtype=np.uint8).tobytes()
            h = hashlib.sha256(pixels).hexdigest()
            buckets[h].append({"split":split,"official_source":source_name,"index":i,
                               "fine_label":int(data[b"fine_labels"][i]),"coarse_label":int(data[b"coarse_labels"][i])})
    duplicate_groups = []
    counts = {a+"/"+b:0 for a,b in itertools.combinations_with_replacement(split_rows,2)}
    label_conflicts = Counter()
    for h, rows in buckets.items():
        if len(rows)<2:
            continue
        for a,b in itertools.combinations(rows,2):
            assert np.array_equal(payloads[a["official_source"]][b"data"][a["index"]],payloads[b["official_source"]][b"data"][b["index"]])
            key = a["split"]+"/"+b["split"]
            counts[key] += 1
            if a["fine_label"]!=b["fine_label"]:
                label_conflicts[key] += 1
        duplicate_groups.append({"pixel_sha256":h,"images":rows})
    duplicate = {"analysis_status":"exploratory exact-pixel audit; splits unchanged",
        "pixel_encoding":"original CIFAR uint8 3072-byte channel-major row, no transform or cue",
        "split_sizes":split_rows,"pair_counts":counts,"label_conflict_pair_counts":dict(label_conflicts),
        "duplicate_group_count":len(duplicate_groups),"groups":duplicate_groups}
    save("duplicate_audit.json",duplicate)

    # Compact final tables retain all original numerical outcomes without internal
    # continuation labels. Evidence status is explicitly separate from outcomes.
    final_rows=[]
    for seed in SEEDS:
        for arm in ARMS:
            r=final[f"{seed}_{arm}"]
            final_rows.append({"seed":seed,"arm":arm,**{c+"_"+k:r[c][k] for c in CONDITIONS for k in ["accuracy","cross_entropy"]},
                **{k:r[k] for k in [*METRICS,"G_clean","flip_rate"]}})
    csvsave("final_metrics.csv",final_rows)
    audit={"development_metric_max_absolute_error":max(errors),"final_CKA_max_absolute_error":max(final_errors),
           "all_input_hashes_unchanged":all(digest(root/p)==v["sha256"] for p,v in inputs.items()),
           "training_executed":False,"model_forward_pass_executed":False,
           "source_code_sha256":digest(Path(__file__)),"input_files":len(inputs)}
    assert audit["all_input_hashes_unchanged"]
    save("input_manifest.json",inputs)
    save("verification.json",audit)
    save("analysis_metadata.json",{"version":"v1","date":"2026-09-28","seeds":SEEDS,
        "prespecified_primary":"final paired behavior and stage2 spatial CKA separation criteria",
        "prespecified_secondary":"two-timepoint development persistence measurements and secondary controls",
        "exploratory":"all new contrasts, absolute temporal changes, decomposition, temporal CKA references, functional overlap and duplicate audit",
        "inference":"descriptive; n=5 training seeds; fixed split; unadjusted t95 only for seed-level observations; pair references dependent",
        "time_alignment":"tail entry and completion are phase-aligned; global epochs vary across seeds",
        "missing_measurements":"no saved model snapshots strictly inside the common tail; no intermediate cue trajectory inferred"})
    print(json.dumps({"verification":audit,"duplicates":counts,"geometry":{k:{g:v["mean"] for g,v in d.items() if isinstance(v,dict) and "mean" in v} for k,d in geometry_summary.items() if k in TIMES},
        "functional_clean":{k:{m:v["mean"] for m,v in d.items()}for k,d in functional_summary["CLEAN"].items()}},indent=2))


if __name__=="__main__":
    main()
