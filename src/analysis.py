"""Auditable CIFAR-100 residual-growth analysis. This module never trains models.

Public metric functions accept NumPy arrays and have no project dependencies.
Undefined statistics are None, never zero. Sample IDs must match exactly as sets;
matching reorders rows but never silently intersects or truncates observations.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import os
import tempfile
import zipfile
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np


def describe(values: Sequence[float | None]) -> dict[str, Any]:
    """Descriptive variation only; correlated seed pairs are not replicates."""
    valid = [float(x) for x in values if x is not None and math.isfinite(float(x))]
    x = np.asarray(valid, dtype=np.float64)
    return {
        "n": len(valid), "missing": len(values) - len(valid),
        "mean": float(x.mean()) if x.size else None,
        "sd": float(x.std(ddof=1)) if x.size > 1 else None,
        "median": float(np.median(x)) if x.size else None,
        "min": float(x.min()) if x.size else None,
        "max": float(x.max()) if x.size else None,
    }


def _ids(values: Any) -> np.ndarray:
    ids = np.asarray(values)
    if ids.ndim != 1 or not ids.size or ids.dtype.kind not in "iuUS":
        raise ValueError("sample_ids must be a nonempty integer/string vector")
    if len(np.unique(ids)) != len(ids):
        raise ValueError("duplicate sample_ids")
    return ids


def align_indices(left_ids: Any, right_ids: Any) -> np.ndarray:
    left, right = _ids(left_ids), _ids(right_ids)
    if left.dtype.kind in "iu" and right.dtype.kind not in "iu":
        raise ValueError("sample ID types differ")
    if left.dtype.kind in "US" and right.dtype.kind not in "US":
        raise ValueError("sample ID types differ")
    lookup = {value: i for i, value in enumerate(right.tolist())}
    if len(left) != len(right) or set(left.tolist()) != set(lookup):
        raise ValueError("sample ID sets differ; partial intersections are forbidden")
    return np.asarray([lookup[value] for value in left.tolist()], dtype=np.int64)


def _log_probs(logits: Any) -> np.ndarray:
    x = np.asarray(logits, dtype=np.float64)
    if x.ndim != 2 or x.shape[0] == 0 or x.shape[1] < 2 or not np.isfinite(x).all():
        raise ValueError("logits must be a finite nonempty N x C matrix, C >= 2")
    shifted = x - x.max(axis=1, keepdims=True)
    if not np.isfinite(shifted).all():
        raise ValueError("logit range overflows float64")
    return shifted - np.log(np.exp(shifted).sum(axis=1, keepdims=True))


def _targets(targets: Any, n: int, classes: int) -> np.ndarray:
    y = np.asarray(targets)
    if y.shape != (n,) or y.dtype.kind not in "iu" or np.any(y < 0) or np.any(y >= classes):
        raise ValueError("targets must be N integer labels in [0, C)")
    return y.astype(np.int64, copy=False)


def classification_metrics(logits: Any, targets: Any) -> dict[str, Any]:
    lp = _log_probs(logits)
    y = _targets(targets, *lp.shape)
    prediction = lp.argmax(axis=1)
    correct = prediction == y
    confusion = np.zeros((lp.shape[1], lp.shape[1]), dtype=np.int64)
    np.add.at(confusion, (y, prediction), 1)
    per_class = []
    for cls in range(lp.shape[1]):
        mask = y == cls
        per_class.append({"class_id": cls, "n": int(mask.sum()),
                          "accuracy": float(correct[mask].mean()) if mask.any() else None})
    return {"n": len(y), "num_classes": lp.shape[1],
            "accuracy": float(correct.mean()), "correct": int(correct.sum()),
            "wrong": int((~correct).sum()),
            "nll": float(-lp[np.arange(len(y)), y].mean()),
            "per_class": per_class, "confusion": confusion.tolist()}


def behavioral_metrics(left_logits: Any, right_logits: Any, targets: Any) -> dict[str, Any]:
    """Left-minus-right signed metrics; inputs must already have aligned rows."""
    l, r = _log_probs(left_logits), _log_probs(right_logits)
    if l.shape != r.shape:
        raise ValueError("paired logits have different shapes")
    y = _targets(targets, *l.shape)
    pl, pr = l.argmax(axis=1), r.argmax(axis=1)
    cl, cr = pl == y, pr == y
    counts = {
        "both_correct": int((cl & cr).sum()),
        "left_correct_right_wrong": int((cl & ~cr).sum()),
        "left_wrong_right_correct": int((~cl & cr).sum()),
        "both_wrong_same_prediction": int((~cl & ~cr & (pl == pr)).sum()),
        "both_wrong_different_prediction": int((~cl & ~cr & (pl != pr)).sum()),
    }
    union = int((~cl | ~cr).sum())
    intersection = int((~cl & ~cr).sum())
    prob_l, prob_r = np.exp(l), np.exp(r)
    log_m = np.logaddexp(l, r) - math.log(2)
    js = 0.5 * ((prob_l * (l - log_m)).sum(axis=1) +
                (prob_r * (r - log_m)).sum(axis=1))
    sample_rows = np.arange(len(y))
    margin_l, margin_r = l.copy(), r.copy()
    margin_l[sample_rows, y] = -np.inf
    margin_r[sample_rows, y] = -np.inf
    margin_delta = ((l[sample_rows, y] - margin_l.max(axis=1)) -
                    (r[sample_rows, y] - margin_r.max(axis=1)))
    return {
        "n": len(y), **counts, "both_wrong": intersection,
        "partition_total": sum(counts.values()),
        "rates": {key: value / len(y) for key, value in counts.items()},
        "left_accuracy": float(cl.mean()), "right_accuracy": float(cr.mean()),
        "accuracy_delta": float(cl.mean() - cr.mean()),
        "disagreement": float((pl != pr).mean()),
        "correctness_disagreement": float((cl != cr).mean()),
        "error_jaccard": intersection / union if union else None,
        "error_jaccard_undefined_reason": "no_errors_in_either_model" if not union else None,
        "js_divergence_nats": float(np.maximum(js, 0).mean()),
        "true_class_probability_delta": float((prob_l[sample_rows, y] - prob_r[sample_rows, y]).mean()),
        "true_class_margin_delta": float(margin_delta.mean()),
        "nll_delta": float((-l[sample_rows, y] + r[sample_rows, y]).mean()),
    }


def centered_gram(features: Any) -> tuple[np.ndarray | None, dict[str, Any]]:
    """Flatten each image, center feature columns, and normalize the linear Gram.

    The scalar rescaling prevents overflow without changing linear CKA. A
    constant representation has undefined CKA, including against itself.
    """
    x = np.asarray(features, dtype=np.float64)
    if x.ndim < 2 or x.shape[0] < 2 or not x.size or not np.isfinite(x).all():
        raise ValueError("features must be finite, with at least two image rows")
    original_shape = list(x.shape)
    x = x.reshape(x.shape[0], -1)
    diagnostics: dict[str, Any] = {"shape": original_shape, "n": x.shape[0],
                                   "features": x.shape[1], "top_pc_variance_fraction": None}
    scale = float(np.max(np.abs(x)))
    if scale:
        x = x / scale
    x = x - x.mean(axis=0, keepdims=True)
    centered_scale = float(np.max(np.abs(x)))
    if centered_scale <= np.finfo(np.float64).eps * 8:
        return None, {**diagnostics, "status": "degenerate", "reason": "zero_or_numerically_constant_variance"}
    x /= centered_scale
    gram = x @ x.T
    norm = float(np.linalg.norm(gram, ord="fro"))
    if not math.isfinite(norm) or norm == 0:
        return None, {**diagnostics, "status": "degenerate", "reason": "invalid_gram_norm"}
    # Exact spectrum on the smaller covariance matrix keeps the diagnostic bounded.
    spectrum = np.linalg.eigvalsh(x.T @ x if x.shape[1] < x.shape[0] else gram)
    total = float(np.maximum(spectrum, 0).sum())
    diagnostics["top_pc_variance_fraction"] = float(max(spectrum[-1], 0) / total)
    return gram / norm, {**diagnostics, "status": "ok"}


def linear_cka(left: Any, right: Any) -> dict[str, Any]:
    a, da = centered_gram(left)
    b, db = centered_gram(right)
    if da["n"] != db["n"]:
        raise ValueError("CKA image row counts differ")
    if a is None or b is None:
        return {"cka": None, "distance": None, "status": "degenerate", "left": da, "right": db}
    cka = float(np.clip(np.sum(a * b), 0, 1))
    return {"cka": cka, "distance": 1 - cka, "status": "ok", "left": da, "right": db}


def _jsonable(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, np.ndarray):
        return _jsonable(value.tolist())
    if isinstance(value, np.generic):
        return _jsonable(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, Path):
        return str(value)
    return value


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _write_json(path: Path, value: Any) -> None:
    _write_text(path, json.dumps(_jsonable(value), indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def _read_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        result = json.load(handle)
    if not isinstance(result, dict):
        raise ValueError(f"expected JSON object: {path}")
    return result


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


_FINAL_STATES = {"COMPLETE", "COMPLETED", "DONE"}
_TECHNICAL_FAILURE_STATES = {"TECHNICAL_FAILURE", "FAILED_TECHNICAL", "TECHNICAL_STOP"}
_BEHAVIOR_THRESHOLDS = {"S_true": 0.02, "G_wrong": 0.02,
                        "wrong_superclass_attraction": 0.03}
_CONDITIONS = ("CLEAN", "ALIGNED", "INDEPENDENT", "WRONG")
_PROGRESSIVE = "PROGRESSIVE_P5"
_ONE_SHOT = "ONE_SHOT_P5"


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, np.number)):
        return None
    return float(value) if math.isfinite(float(value)) else None


def _t_description(values: Sequence[float | None]) -> dict[str, Any]:
    result = describe(values)
    result.update({"ci95": None, "ci_method": "descriptive Student t, df=4; five seeds only",
                   "independent_unit": "seed"})
    if result["n"] == 5 and result["missing"] == 0:
        radius = 2.7764451051977987 * result["sd"] / math.sqrt(5)
        result["ci95"] = [result["mean"] - radius, result["mean"] + radius]
    return result


def _fmt(value: Any, digits: int = 4) -> str:
    return "YOK" if value is None else f"{value:.{digits}f}" if isinstance(value, float) else str(value)


def _load_artifact(root: Path, relative: str, issues: list[str]) -> tuple[dict, dict]:
    path = root / relative
    if not path.is_file():
        issues.append(f"Eksik dosya: {relative}")
        return {}, {"path": relative, "status": "missing", "sha256": None}
    try:
        before = _sha256(path)
        data = _read_json(path)
        after = _sha256(path)
        if before != after:
            raise ValueError("dosya okunurken degisti; yeniden raporlayin")
        return data, {"path": relative, "status": "read", "sha256": after}
    except (OSError, ValueError) as error:
        issues.append(f"Okunamayan dosya {relative}: {error}")
        return {}, {"path": relative, "status": "invalid", "sha256": None}


def _protocol(config: dict, issues: list[str]) -> tuple[list[int], list[str]]:
    seeds = config.get("seeds", config.get("main_seeds", []))
    methods = config.get("methods", config.get("arms", []))
    if isinstance(methods, dict):
        methods = list(methods)
    if isinstance(methods, list) and methods and isinstance(methods[0], dict):
        methods = [method.get("name", method.get("method")) for method in methods]
    if not isinstance(seeds, list) or any(type(s) is not int for s in seeds) or len(set(seeds)) != len(seeds):
        issues.append("Kilitli seed listesi gecersiz")
        seeds = []
    if not isinstance(methods, list) or any(not isinstance(m, str) for m in methods) or len(set(methods)) != len(methods):
        issues.append("Kilitli yontem listesi gecersiz")
        methods = []
    if len(seeds) != 5 or len(methods) != 5:
        issues.append("P5 bes seed ve bes yontem gerektirir; protokol tamamlanmamis")
    if not {_PROGRESSIVE, _ONE_SHOT}.issubset(methods):
        issues.append("Birincil PROGRESSIVE/ONE_SHOT karsilastirmasi protokolde eksik")
    return seeds, methods


def _validated_runs(config: dict, manifest: dict, evaluations: dict, issues: list[str]) -> tuple[list, dict]:
    seeds, methods = _protocol(config, issues)
    runs = manifest.get("runs", {})
    if not isinstance(runs, dict):
        issues.append("Manifest runs bir nesne olmali")
        runs = {}
    rows, eligible = [], {}
    for seed, method in itertools.product(seeds, methods):
        run_id = f"{seed}_{method}"
        run = runs.get(run_id, {})
        if not isinstance(run, dict):
            run = {}
        status = str(run.get("status", "NOT_RUN")).upper()
        evaluation = evaluations.get(run_id, {})
        if not isinstance(evaluation, dict):
            evaluation = {}
        identity_ok = run.get("seed") == seed and run.get("method") == method
        eval_identity_ok = evaluation.get("seed") == seed and evaluation.get("method") == method
        final = status in _FINAL_STATES and identity_ok
        eval_valid = final and eval_identity_ok
        row = {"run_id": run_id, "seed": seed, "method": method, "status": status,
               "epoch": run.get("epoch"), "tail_start": run.get("tail_start"),
               "final_training_complete": final, "evaluation_available": eval_valid,
               "checkpoint": run.get("checkpoint"), "path": run.get("path"), "hash": run.get("hash"),
               "growth_events": run.get("growth_events", []),
               "history": run.get("history", []), "metrics": {}}
        if run and not identity_ok:
            issues.append(f"Manifest kimligi uyusmuyor: {run_id}")
        if evaluation and not eval_identity_ok:
            issues.append(f"Degerlendirme kimligi uyusmuyor: {run_id}")
        if eval_valid:
            for condition in _CONDITIONS:
                supplied = evaluation.get(condition, {})
                if not isinstance(supplied, dict):
                    supplied = {}
                metrics = {}
                for key in ("accuracy", "cross_entropy", "correct", "wrong", "n"):
                    value = _number(supplied.get(key))
                    valid = value is not None and value >= 0
                    if key == "accuracy":
                        valid = valid and value <= 1
                    if key in {"correct", "wrong", "n"}:
                        valid = valid and value.is_integer()
                    metrics[key] = value if valid else None
                    if supplied.get(key) is not None and not valid:
                        issues.append(f"Gecersiz metrik: {run_id}/{condition}/{key}")
                row["metrics"][condition] = metrics
            for key in (*_BEHAVIOR_THRESHOLDS, "G_clean", "flip_rate"):
                value = _number(evaluation.get(key))
                low = 0 if key in {"flip_rate", "wrong_superclass_attraction"} else -1
                if value is not None and not low <= value <= 1:
                    issues.append(f"Gecersiz metrik: {run_id}/{key}")
                    value = None
                row["metrics"][key] = value
            # Preserve optional per-example behavioral counts produced by the evaluator.
            row["behavioral_counts"] = evaluation.get("behavioral_counts")
            required = [row["metrics"][condition][metric] for condition in _CONDITIONS
                        for metric in ("accuracy", "cross_entropy")]
            required += [row["metrics"][metric] for metric in (*_BEHAVIOR_THRESHOLDS, "G_clean", "flip_rate")]
            row["evaluation_complete"] = all(value is not None for value in required)
            eligible[run_id] = row
        else:
            row["evaluation_complete"] = False
        rows.append(row)
    return rows, eligible


def _behavior_summary(rows: list, seeds: list[int], methods: list[str]) -> dict:
    lookup = {row["run_id"]: row for row in rows if row["evaluation_available"]}
    arm_summary = {}
    for method in methods:
        group = [lookup.get(f"{seed}_{method}", {}).get("metrics", {}) for seed in seeds]
        arm_summary[method] = {
            condition: {metric: _t_description([r.get(condition, {}).get(metric) for r in group])
                        for metric in ("accuracy", "cross_entropy")}
            for condition in _CONDITIONS
        }
        arm_summary[method].update({metric: _t_description([r.get(metric) for r in group])
                                   for metric in (*_BEHAVIOR_THRESHOLDS, "G_clean", "flip_rate")})
    pairs = []
    for seed in seeds:
        a = lookup.get(f"{seed}_{_PROGRESSIVE}", {}).get("metrics", {})
        b = lookup.get(f"{seed}_{_ONE_SHOT}", {}).get("metrics", {})
        differences = {}
        for metric in (*_BEHAVIOR_THRESHOLDS, "G_clean", "flip_rate", "clean_accuracy"):
            av = a.get("CLEAN", {}).get("accuracy") if metric == "clean_accuracy" else a.get(metric)
            bv = b.get("CLEAN", {}).get("accuracy") if metric == "clean_accuracy" else b.get(metric)
            differences[metric] = av - bv if av is not None and bv is not None else None
        for condition in _CONDITIONS:
            for metric in ("accuracy", "cross_entropy"):
                av, bv = a.get(condition, {}).get(metric), b.get(condition, {}).get(metric)
                differences[f"{condition}_{metric}"] = av - bv if av is not None and bv is not None else None
        pairs.append({"seed": seed, **differences})
    screens = {}
    for metric, threshold in _BEHAVIOR_THRESHOLDS.items():
        values = [row[metric] for row in pairs]
        stats = _t_description(values)
        positive = sum(x is not None and x > 0 for x in values)
        negative = sum(x is not None and x < 0 for x in values)
        sign_count = positive if stats["mean"] is not None and stats["mean"] > 0 else negative
        screens[metric] = {**stats, "threshold": threshold,
                           "same_sign_seeds": sign_count, "positive": positive, "negative": negative,
                           "passed": (abs(stats["mean"]) >= threshold and sign_count >= 4)
                           if len(seeds) == 5 and stats["n"] == 5 else None}
    clean = _t_description([row["clean_accuracy"] for row in pairs])
    clean["optimization_confound_flag"] = abs(clean["mean"]) >= 0.02 if clean["n"] == 5 else None
    complete = len(seeds) == 5 and all(screen["n"] == 5 for screen in screens.values())
    return {"direction": f"{_PROGRESSIVE} minus {_ONE_SHOT}", "arms": arm_summary,
            "paired_seeds": pairs, "screens": screens,
            "paired_endpoint_stats": {key: _t_description([row[key] for row in pairs])
                                       for key in pairs[0] if key != "seed"} if pairs else {},
            "screen_passed": any(screen["passed"] for screen in screens.values()) if complete else None,
            "clean_accuracy_delta": clean,
            "interpretation": "Effect-size screens, not significance tests. CI: descriptive, five seed pairs."}


def _representation_summary(representations: dict, eligible: dict, seeds: list[int], issues: list[str]) -> dict:
    raw = representations.get("pairs", [])
    if not isinstance(raw, list):
        issues.append("Temsil pairs listesi gecersiz")
        raw = []
    validated, by_key, duplicates = [], {}, set()
    for pair in raw:
        if not isinstance(pair, dict):
            issues.append("Gecersiz temsil cifti")
            continue
        a, b = pair.get("a"), pair.get("b")
        if not isinstance(a, str) or not isinstance(b, str) or a == b or a not in eligible or b not in eligible:
            continue
        endpoint, layout = pair.get("endpoint"), pair.get("layout")
        if not isinstance(endpoint, str) or not isinstance(layout, str):
            issues.append("Temsil endpoint/layout eksik")
            continue
        layout = {"spatial_flat": "spatial", "spatial_flatten": "spatial"}.get(layout, layout)
        key = (*sorted((a, b)), endpoint, layout)
        cka, distance = _number(pair.get("cka")), _number(pair.get("D"))
        if cka is not None and not 0 <= cka <= 1:
            issues.append(f"Aralik disi CKA: {a}/{b}/{endpoint}/{layout}")
            continue
        if distance is not None and not 0 <= distance <= 1:
            issues.append(f"Aralik disi D: {a}/{b}/{endpoint}/{layout}")
            continue
        if cka is not None and distance is not None and abs(1 - cka - distance) > 1e-6:
            issues.append(f"D != 1-CKA: {a}/{b}/{endpoint}/{layout}")
            continue
        if distance is None and cka is not None:
            distance = 1 - cka
        if cka is None and distance is not None:
            cka = 1 - distance
        record = {**pair, "layout": layout, "cka": cka, "D": distance}
        if key in by_key:
            duplicates.add(key)
            issues.append(f"Tekrarlanan temsil cifti kullanilmadi: {key}")
        else:
            by_key[key] = record
    validated = [record for key, record in by_key.items() if key not in duplicates]
    primary = [pair for pair in validated if pair["endpoint"] == "stage2" and pair["layout"] == "spatial"]
    paired, within = {}, {_PROGRESSIVE: [], _ONE_SHOT: []}
    for pair in primary:
        a, b = eligible[pair["a"]], eligible[pair["b"]]
        if a["seed"] == b["seed"] and {a["method"], b["method"]} == {_PROGRESSIVE, _ONE_SHOT}:
            paired[a["seed"]] = pair
    matched_seeds = [seed for seed in seeds if paired.get(seed, {}).get("D") is not None]
    for pair in primary:
        a, b = eligible[pair["a"]], eligible[pair["b"]]
        if a["method"] == b["method"] and a["method"] in within and a["seed"] != b["seed"]:
            if a["seed"] in matched_seeds and b["seed"] in matched_seeds:
                within[a["method"]].append(pair)
    within_stats = {method: describe([pair["D"] for pair in group]) for method, group in within.items()}
    reference = None
    if all(stats["n"] for stats in within_stats.values()):
        reference = sum(stats["mean"] for stats in within_stats.values()) / 2
    paired_values = [paired.get(seed, {}).get("D") for seed in seeds]
    paired_stats = _t_description(paired_values)
    above = sum(value is not None and reference is not None and value > reference for value in paired_values)
    complete = (len(seeds) == 5 and paired_stats["n"] == 5 and
                all(stats["n"] == 10 for stats in within_stats.values()))
    excess = paired_stats["mean"] - reference if reference is not None and paired_stats["mean"] is not None else None
    return {"endpoint": "stage2", "layout": "spatial", "distance": "D=1-CKA",
            "paired": [{"seed": seed, "D": paired.get(seed, {}).get("D"),
                        "cka": paired.get(seed, {}).get("cka")} for seed in seeds],
            "paired_stats": paired_stats, "within": within, "within_stats": within_stats,
            "reference": reference, "mean_paired_minus_reference": excess,
            "paired_above_reference": above, "required_above_reference": 4,
            "margin": 0.02, "matched_seeds": matched_seeds, "complete": complete,
            "screen_passed": excess >= 0.02 and above >= 4 if complete else None,
            "reference_note": "0.5*(mean within PROGRESSIVE + mean within ONE_SHOT); pairs share seeds; no pairwise t test",
            "all_valid_pairs": validated, "drift": representations.get("drift", []),
            "top_pc": representations.get("top_pc", [])}


def _decision(manifest: dict, rows: list, behavior: dict, representation: dict, issues: list[str]) -> dict:
    status = str(manifest.get("status", "NOT_STARTED")).upper()
    complete = (status in _FINAL_STATES and len(rows) == 25 and
                all(row["final_training_complete"] and row["evaluation_complete"] for row in rows) and
                representation["complete"] and behavior["screen_passed"] is not None and not issues)
    recommendation = None
    detail = None
    if status in _TECHNICAL_FAILURE_STATES:
        verdict = "TECHNICAL_FAILURE"
        recommendation = "INCONCLUSIVE_TECHNICAL"
        detail = "Teknik arizayi giderin; bu kosudan bilimsel olumlu/olumsuz sonuc cikarmayin."
    elif not complete:
        verdict = "PENDING" if status not in _FINAL_STATES else "INCOMPLETE_ARTIFACTS"
    else:
        b, r = behavior["screen_passed"], representation["screen_passed"]
        confound = behavior["clean_accuracy_delta"]["optimization_confound_flag"]
        if b and r:
            verdict = "BOTH_SCREENS_PASSED"
            detail = "Birlikte davranis ve temsil sinyali var; bagimsiz dogrulama gerekir."
        elif b:
            verdict = "BEHAVIOR_ONLY"
            detail = "Davranissal sinyal var; onceden belirlenen stage2 temsil ekrani desteklenmedi."
        elif r:
            verdict = "REPRESENTATION_ONLY"
            detail = "Temsil sinyali var; davranissal veya mekanistik basari olarak yorumlanamaz."
        else:
            verdict = "NEITHER_SCREEN_PASSED"
            detail = "Bu protokolde ilerleme esigi desteklenmedi; esdegerlik veya etkinin yoklugu kanitlanmadi."
        recommendation = "CONTINUE_H2" if b or r else "STOP_H2"
        if confound:
            detail += " Clean accuracy farki en az 0.02: optimizasyon/performance farki yorumu karistiriyor."
    return {"manifest_status": status, "complete": complete, "verdict": verdict,
            "recommendation": recommendation, "recommendation_detail": detail,
            "behavior_screen": behavior["screen_passed"], "representation_screen": representation["screen_passed"],
            "optimization_confound": behavior["clean_accuracy_delta"]["optimization_confound_flag"],
            "note": "Esikler kaynak/pratik etki marjlaridir; istatistiksel anlamlilik veya esdegerlik testi degildir."}


def _resource_summary(rows: list) -> list[dict]:
    resources = []
    for row in rows:
        history = row["history"] if isinstance(row["history"], list) else []
        history = [entry for entry in history if isinstance(entry, dict)]
        wall = [_number(entry.get("seconds")) for entry in history]
        cpu = [_number(entry.get("cpu_seconds")) for entry in history]
        events = row["growth_events"] if isinstance(row["growth_events"], list) else []
        epoch, tail_start = _number(row["epoch"]), _number(row["tail_start"])
        resources.append({"run_id": row["run_id"], "method": row["method"], "seed": row["seed"],
                          "logged_epochs": len(history), "completed_epoch": epoch,
                          "observed_wall_seconds": sum(x for x in wall if x is not None) if any(x is not None for x in wall) else None,
                          "observed_cpu_seconds": sum(x for x in cpu if x is not None) if any(x is not None for x in cpu) else None,
                          "wall_missing_epochs": sum(x is None for x in wall),
                          "cpu_missing_epochs": sum(x is None for x in cpu),
                          "tail_epochs_observed": max(0, epoch - tail_start) if epoch is not None and tail_start is not None else None,
                          "growth_events": len(events),
                          "forced_growth_events": sum(isinstance(e, dict) and e.get("forced_growth") is True for e in events),
                          "block_epochs": sum(e.get("block_epochs", 0) for e in history) if history else None})
    return resources


def _metrics_csv(summary: dict) -> str:
    records = []
    for run in summary["runs"]:
        record = {key: run.get(key) for key in ("run_id", "seed", "method", "status", "epoch", "tail_start")}
        record.update({"record_type": "run", "final_training_complete": run["final_training_complete"],
                       "evaluation_complete": run["evaluation_complete"]})
        for condition in _CONDITIONS:
            for metric in ("accuracy", "cross_entropy", "correct", "wrong", "n"):
                record[f"{condition}_{metric}"] = run["metrics"].get(condition, {}).get(metric)
        for metric in (*_BEHAVIOR_THRESHOLDS, "G_clean", "flip_rate"):
            record[metric] = run["metrics"].get(metric)
        records.append(record)
    for pair in summary["behavior"]["paired_seeds"]:
        records.append({"record_type": "paired_behavior", "seed": pair["seed"],
                        **{f"delta_{key}": value for key, value in pair.items() if key != "seed"}})
    for pair in summary["representations"]["all_valid_pairs"]:
        records.append({"record_type": "representation_pair",
                        **{key: pair.get(key) for key in ("a", "b", "endpoint", "layout", "cka", "D")}})
    keys = ["record_type", "run_id", "seed", "method", "status"]
    keys += sorted({key for record in records for key in record} - set(keys))
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=keys)
    writer.writeheader()
    writer.writerows(records)
    return stream.getvalue()


def _figures(root: Path, summary: dict) -> list[str]:
    cache = root / "outputs" / ".matplotlib"
    cache.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(cache))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap

    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "savefig.dpi": 160})
    directory = root / "figures"
    directory.mkdir(parents=True, exist_ok=True)
    files = []
    seeds, methods = summary["expected_seeds"], summary["expected_methods"]
    colors = ["#207567", "#c54459", "#4a68a6", "#a26912", "#776574"]

    def save(fig, name):
        fig.tight_layout()
        for extension in ("png", "pdf"):
            relative = f"figures/{name}.{extension}"
            fig.savefig(root / relative, bbox_inches="tight")
            files.append(relative)
        plt.close(fig)

    def empty(ax, message="Final veri henuz yok"):
        ax.text(0.5, 0.5, message, ha="center", va="center", transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])

    lookup = {row["run_id"]: row for row in summary["runs"]}
    fig, ax = plt.subplots(figsize=(10, 4))
    if methods and seeds:
        coverage = np.zeros((len(methods), len(seeds)))
        for i, method in enumerate(methods):
            for j, seed in enumerate(seeds):
                row = lookup[f"{seed}_{method}"]
                coverage[i, j] = (3 if row["evaluation_complete"] else 2 if row["final_training_complete"]
                                  else 1 if row["status"] != "NOT_RUN" else 0)
        ax.imshow(coverage, vmin=0, vmax=3, aspect="auto",
                  cmap=ListedColormap(["#e4e5e7", "#e1b556", "#72a4b6", "#428565"]))
        for i, method in enumerate(methods):
            for j, seed in enumerate(seeds):
                row = lookup[f"{seed}_{method}"]
                ax.text(j, i, f"{row['status']}\nepoch={_fmt(row['epoch'])}", ha="center", va="center", fontsize=7)
        ax.set_xticks(range(len(seeds)), seeds)
        ax.set_yticks(range(len(methods)), methods)
        ax.set_xlabel("Seed")
    else:
        empty(ax, "Kilitli bes-seed / bes-kol protokolu eksik")
    ax.set_title(f"Tamamlanma: {summary['completed_training_runs']}/25 egitim; {summary['complete_evaluation_runs']}/25 final degerlendirme")
    save(fig, "final_completion")

    fig, axes = plt.subplots(2, max(len(methods), 1), figsize=(max(12, len(methods) * 3), 6), squeeze=False)
    for col, method in enumerate(methods or ["Protokol eksik"]):
        for row_index, (train_key, dev_key, title) in enumerate((
                ("train_loss", "dev_loss", "Cross-entropy"),
                ("train_accuracy", "dev_accuracy", "Accuracy"))):
            ax = axes[row_index, col]
            count = 0
            for i, seed in enumerate(seeds):
                history = lookup.get(f"{seed}_{method}", {}).get("history", [])
                if not isinstance(history, list):
                    continue
                for key, style in ((train_key, "--"), (dev_key, "-")):
                    points = [(e.get("epoch"), e.get(key)) for e in history if isinstance(e, dict)
                              and _number(e.get("epoch")) is not None and _number(e.get(key)) is not None]
                    if points:
                        ax.plot(*zip(*points), color=colors[i % len(colors)], linestyle=style,
                                linewidth=0.9, label=f"s{seed} {'train' if style == '--' else 'dev'}")
                        count += 1
            if not count:
                empty(ax, "Kayitli egitim verisi yok")
            ax.set_title(f"{method}\n{title}", fontsize=8)
            ax.set_xlabel("Global epoch")
            ax.grid(alpha=0.15)
    fig.suptitle("Gozlenen egitim gecmisi: train kesikli, clean development duz; final test degildir")
    save(fig, "final_learning_curves")

    fig, axes = plt.subplots(1, 4, figsize=(15, 4), squeeze=False)
    for ax, condition in zip(axes[0], _CONDITIONS):
        count = 0
        for i, method in enumerate(methods):
            vals = [(j, lookup[f"{seed}_{method}"]["metrics"].get(condition, {}).get("accuracy")) for j, seed in enumerate(seeds)]
            for j, value in vals:
                if value is not None:
                    ax.scatter(i + (j - 2) * 0.055, value, color=colors[i % 5], s=25)
                    count += 1
            stats = summary["behavior"]["arms"][method][condition]["accuracy"]
            if stats["mean"] is not None:
                ax.plot([i - 0.18, i + 0.18], [stats["mean"]] * 2, color="black")
        if not count:
            empty(ax)
        else:
            ax.set_xticks(range(len(methods)), [m.replace("_", "\n") for m in methods], fontsize=6)
            ax.set_ylim(0, 1)
        ax.set_title(condition)
        ax.set_ylabel("Final accuracy")
        ax.grid(axis="y", alpha=0.2)
    save(fig, "final_behavior_conditions")

    fig, axes = plt.subplots(1, 4, figsize=(14, 4))
    for ax, metric in zip(axes, (*_BEHAVIOR_THRESHOLDS, "clean_accuracy")):
        values = [p[metric] for p in summary["behavior"]["paired_seeds"]]
        points = [(seed, value) for seed, value in zip(seeds, values) if value is not None]
        if points:
            ax.scatter(*zip(*points), color=colors[0])
            threshold = _BEHAVIOR_THRESHOLDS.get(metric, 0.02)
            ax.axhline(threshold, color=colors[1], linestyle="--", linewidth=0.8)
            ax.axhline(-threshold, color=colors[1], linestyle="--", linewidth=0.8)
            ax.axhline(0, color="gray", linewidth=0.6)
            ax.set_xticks(seeds)
        else:
            empty(ax)
        ax.set_title(metric)
        ax.set_xlabel("Seed")
        ax.set_ylabel("PROGRESSIVE_P5 - ONE_SHOT_P5")
    fig.suptitle("Eslesmis final davranis; kesikli cizgiler pratik marj, anlamlilik esigi degildir")
    save(fig, "final_paired_behavior")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    representation = summary["representations"]
    groups = [[p["D"] for p in representation["paired"]],
              [p["D"] for p in representation["within"][_PROGRESSIVE]],
              [p["D"] for p in representation["within"][_ONE_SHOT]]]
    count = 0
    for i, values in enumerate(groups):
        finite = [value for value in values if value is not None]
        for j, value in enumerate(finite):
            ax.scatter(i + (j - (len(finite) - 1) / 2) * 0.025, value, color=colors[i], s=30)
        if finite:
            ax.plot([i - 0.18, i + 0.18], [np.mean(finite)] * 2, color="black")
            count += len(finite)
    if representation["reference"] is not None:
        ax.axhline(representation["reference"], color="gray", label="Simetrik within referansi")
        ax.axhline(representation["reference"] + 0.02, color=colors[1], linestyle="--", label="Referans + 0.02")
        ax.legend(fontsize=8)
    if not count:
        empty(ax, "Final stage2 spatial CKA cifti henuz yok")
    else:
        ax.set_xticks([0, 1, 2], ["P/O ayni seed (5)", "Within P (10 bagimli cift)", "Within O (10 bagimli cift)"])
        ax.set_ylim(0, 1)
    ax.set_title("Birincil temsil: stage2 spatial, D = 1 - lineer CKA")
    ax.set_ylabel("D")
    save(fig, "final_stage2_cka")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, field, title in zip(axes, ("observed_wall_seconds", "observed_cpu_seconds"), ("Kayitli wall time", "Kayitli process CPU time")):
        points = 0
        for i, method in enumerate(methods):
            vals = [r[field] / 3600 for r in summary["resources"] if r["method"] == method and r[field] is not None]
            if vals:
                ax.scatter([i] * len(vals), vals, color=colors[i % 5])
                points += len(vals)
        if not points:
            empty(ax, "Olculmus kaynak kaydi yok")
        else:
            ax.set_xticks(range(len(methods)), [m.replace("_", "\n") for m in methods], fontsize=7)
        ax.set_title(title)
        ax.set_ylabel("Saat; gozlenen kisim")
    save(fig, "final_resources")
    return files


def _render_reports(root: Path, summary: dict) -> None:
    decision, behavior, reps = summary["decision"], summary["behavior"], summary["representations"]
    pending = not decision["complete"]
    lines = ["# CIFAR-100 residual P5 final raporu", "",
             f"Rapor zamani (UTC): {summary['generated_at']}", "",
             f"**Durum: {decision['manifest_status']}; analiz: {decision['verdict']}.**",
             f"Tamamlanan egitim: {summary['completed_training_runs']}/25. Tam final degerlendirme: {summary['complete_evaluation_runs']}/25.",
             ""]
    if pending:
        lines += ["Bu bir durum raporudur. Eksik kosularin final sonuclari hesaplanmadi, tahmin edilmedi veya sifirla doldurulmadi.",
                  "Final tavsiye beklemede (JSON null)." if decision["recommendation"] is None else decision["recommendation_detail"], ""]
    else:
        lines += [f"Tavsiye: **{decision['recommendation']}**. {decision['recommendation_detail']}", ""]
    lines += ["## Deney sorusu ve kapsam", "",
              "Birincil H2, ortak sig kontrol noktasindan baslayan PROGRESSIVE_P5 ile ONE_SHOT_P5 arasindaki egitim-yolu farkidir.",
              "DEEP_FROM_START_RANDOM, DEEP_FROM_START_ZERORES ve SHALLOW_CONTINUE aciklayici kollardir. Sig kolun nihai mimarisi derin kollarla ayni degildir.",
              "Davranis farki, temsil geometrisi ve parametre esitligi farkli iddialardir; CKA mekanizma kaniti sayilmaz.",
              "", f"Kilitli seedler: {summary['expected_seeds']}",
              f"Kilitli yontemler: {', '.join(summary['expected_methods']) or 'YOK'}", "",
              f"Manifest config_hash: `{summary['config_hash']}`", "",
              "## Final davranis", "",
              "Degerler tamamlanan final degerlendirmelerden gelir. Eksik seedler ortalamaya sifir olarak girmez.",
              "CLEAN yamasiz, ALIGNED dogru ipuculu, INDEPENDENT bagimsiz ipuculu, WRONG yanlis ust-sinif ipuculu kosuldur.",
              "", "| Kol | n CLEAN | CLEAN acc | ALIGNED acc | INDEPENDENT acc | WRONG acc | CLEAN CE |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for method, metrics in behavior["arms"].items():
        values = [metrics[c]["accuracy"]["mean"] for c in _CONDITIONS]
        lines.append(f"| {method} | {metrics['CLEAN']['accuracy']['n']} | " + " | ".join(_fmt(v) for v in values) + f" | {_fmt(metrics['CLEAN']['cross_entropy']['mean'])} |")
    lines += ["", "Her kolun dort kosuldaki cross-entropy/accuracy, S_true, G_wrong, G_clean, flip_rate ve wrong_superclass_attraction metrikleri CSV/JSON icindedir.",
              "Dogru/yanlis sayilari evaluator tarafindan saglanmadiysa accuracy'den yuvarlanarak uretilmez.",
              "", "### Eslesmis davranis ekranlari", "",
              "Yon: PROGRESSIVE_P5 - ONE_SHOT_P5. Esik, mutlak eslesmis ortalamaya uygulanir; mutlak farklarin ortalamasi kullanilmaz.",
              "En az 4/5 seed ortalama ile ayni isarette olmali. Sifir fark ayni-isaret sayisina katilmaz. Uc davranis ekranindan biri yeterlidir.",
              "", "| Metrik | n | Ortalama fark | SD | Betimsel %95 t araligi | Ayni isaret | Marj | Gecti |",
              "| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |"]
    for metric, stats in behavior["screens"].items():
        ci = stats["ci95"]
        lines.append(f"| {metric} | {stats['n']} | {_fmt(stats['mean'])} | {_fmt(stats['sd'])} | " +
                     (f"[{_fmt(ci[0])}, {_fmt(ci[1])}]" if ci else "YOK") +
                     f" | {stats['same_sign_seeds']}/5 | {stats['threshold']} | {_fmt(stats['passed'])} |")
    clean = behavior["clean_accuracy_delta"]
    lines += ["", f"Clean accuracy eslesmis ortalama farki: {_fmt(clean['mean'])}; |fark| >= 0.02 optimizasyon karistiricisi: {_fmt(clean['optimization_confound_flag'])}.",
              "t araligi yalniz bes seed tamamlandiginda df=4 ile hesaplanir; bagimsiz ve yaklasik normal seed farklari varsayimina dayanan betimsel bir ozet olup bes seed belirsizligi zayif belirler.",
              "", "## Birincil stage2 spatial CKA", "",
              "Her goruntu bir satirdir; spatial flatten, GAP ile degistirilmez. D=1-CKA. Degenerate veya eksik CKA degeri YOK olarak kalir.",
              "", "| Seed | P/O eslesmis CKA | D |", "| --- | ---: | ---: |"]
    for pair in reps["paired"]:
        lines.append(f"| {pair['seed']} | {_fmt(pair['cka'])} | {_fmt(pair['D'])} |")
    lines += ["", f"Eslesmis D ortalamasi: {_fmt(reps['paired_stats']['mean'])}, n={reps['paired_stats']['n']}/5.",
              f"Simetrik within referansi: {_fmt(reps['reference'])}. Eslesmis ortalama - referans: {_fmt(reps['mean_paired_minus_reference'])}.",
              f"Referansin ustundeki eslesmis seed: {reps['paired_above_reference']}/5. Temsil ekrani: {_fmt(reps['screen_passed'])}.",
              "Referans = (within-P ortalamasi + within-O ortalamasi)/2; tam kosuda her yontemde 10 farkli-seed cifti vardir.",
              "Ekran: eslesmis D ortalamasi referanstan en az 0.02 buyuk ve en az 4/5 eslesmis D referanstan buyuk.",
              "Within ciftleri ayni seedleri paylasir. 20 bagimsiz deney gibi t testi veya standart hata hesaplanmaz.",
              "Kismi CKA referansi yalniz eslesmis CKA'si bulunan ortak seedlerden uretilir; eksik ciftler varsa ekran karari verilmez.",
              "Diger endpoint/layout ciftleri, drift ve top-PC tanilari JSON'da ikincil olarak korunur.",
              "", "## Egitim ve kaynak denetimi", "",
              "| Kosu | Durum | Epoch | Tail baslangic | Kayitli wall sn | Kayitli CPU sn | Zorunlu buyume |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    resources = {r["run_id"]: r for r in summary["resources"]}
    for row in summary["runs"]:
        resource = resources[row["run_id"]]
        lines.append(f"| {row['run_id']} | {row['status']} | {_fmt(row['epoch'])} | {_fmt(row['tail_start'])} | " +
                     f"{_fmt(resource['observed_wall_seconds'])} | {_fmt(resource['observed_cpu_seconds'])} | {resource['forced_growth_events']} |")
    lines += ["", "Kaynak toplamlari yalniz kayitli epochlarin gozlenen kisimlaridir; profile tahmini olculmus egitim suresi sayilmaz.",
              "P5 eklenme zamanlari, forced_growth, son block_epochs, tail ve checkpoint bilgileri JSON'da bulunur.",
              "Ayni ornek/epoch maruziyeti ayni FLOP veya ayni derinlikte maruziyet demek degildir. Bu farklar H2 mekanizma yorumunu sinirlar.",
              "", "## Veri butunlugu ve eksikler", ""]
    lines += [f"- {issue}" for issue in summary["issues"]] or ["Kayitli veri butunlugu sorunu yok."]
    lines += ["", "## Kaynaklar ve dosyalar", "",
              "Sinirli birincil kaynak taramasi: [LITERATURE_NOTES_TR.md](LITERATURE_NOTES_TR.md).",
              "[CKA yontemi](https://proceedings.mlr.press/v97/kornblith19a.html) ve [CKA sinirlari](https://arxiv.org/abs/2210.16156) birlikte dikkate alindi.",
              "Onceki projelerin deney sonuclari buraya tasinmadi; bu modul eski proje kodu import etmez.",
              "", "- outputs/final_summary.json: kaynak hashleri, eksikler, ham seed/cift degerleri, ekranlar ve karar.",
              "- outputs/final_metrics.csv: kosu, eslesmis davranis ve temsil cifti satirlari; bos hucre olculmeyen degerdir.",
              "- figures/final_*.png ve .pdf: gozlenen veriler; veri yoksa acikca belirtilir.",
              "- final_review_bundle.zip: raporlar, bu analiz ve literatur, kaynak JSON'lar, CSV/JSON ozet ve figurlar.", ""]
    _write_text(root / "FINAL_REPORT_TR.md", "\n".join(lines))
    handoff = ["# CIFAR-100 residual P5 devir notu", "",
               f"Durum: {decision['manifest_status']}; analiz: {decision['verdict']}.",
               f"Tamamlanan egitim {summary['completed_training_runs']}/25, final degerlendirme {summary['complete_evaluation_runs']}/25.",
               f"Tavsiye: {decision['recommendation'] or 'BEKLEMEDE (null)' }.",
               decision["recommendation_detail"] or "Kosu tamamlanmadan bilimsel tavsiye verilmez.", "",
               "Raporu yenileme: proje kokunden `.venv/bin/python analysis.py --root .`.",
               "Python API: `from analysis import build_report; build_report(root)`.",
               "Bu komut egitim, veri indirme, test payload acma veya model degerlendirmesi baslatmaz; yalniz kayitli JSON artefaktlarini okur.",
               "", "## Devralinacak durum", "",
               "Egitim/resume icin mevcut trainer ve manifest kullanilmali; analiz modulu checkpointleri degistirmez.",
               "Final test erisimi ve evaluator trainer sorumlulugundadir. Araya giren kosuda history/development degerleri final test yerine kullanilmaz.",
               "Bes seed ve bes kol tamamlanmasi, son degerlendirmeler ve stage2 spatial CKA kapsamiyla birlikte kontrol edilir.",
               "RUNNING durumunda `recommendation` null kalir. Teknik ariza yalniz manifestin acik teknik-ariza durumu ile raporlanir.",
               "", "## Sinirlar", "",
               "Kaynak/pratik etki esikleri anlamlilik testi degildir. Bes seed t araliklari betimseldir. Within-seed ciftleri bagimlidir.",
               "Davranis veya temsil sinyalinden biri CONTINUE_H2 icin kaynak ayirma gerekcesi olabilir; birlikte sinyal daha gucludur.",
               "Clean accuracy farki >=0.02 optimizasyon karistiricisi olarak belirtilir. Negatif ekran esdegerlik kaniti degildir.",
               "", "## Eksikler", ""]
    handoff += [f"- {issue}" for issue in summary["issues"]] or ["Kayitli eksik yok."]
    handoff += ["", "Ayrinti: FINAL_REPORT_TR.md, outputs/final_summary.json, outputs/final_metrics.csv ve final_review_bundle.zip.", ""]
    _write_text(root / "FINAL_HANDOFF_TR.md", "\n".join(handoff))


def build_report(root: Path) -> dict[str, Any]:
    """Build complete or pending reports from the parent's authoritative artifacts.

    Reads config/final_locked_config.json, FINAL_RUN_MANIFEST.json,
    outputs/evaluations.json and outputs/representations.json. Returns exactly
    the JSON-compatible dictionary written to outputs/final_summary.json.
    Missing artifacts produce an explicit pending report, not inferred results.
    """
    root = Path(root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    issues: list[str] = []
    loaded = [_load_artifact(root, path, issues) for path in (
        "config/final_locked_config.json", "FINAL_RUN_MANIFEST.json",
        "outputs/evaluations.json", "outputs/representations.json")]
    config, manifest, evaluations, representations = [item[0] for item in loaded]
    provenance = [item[1] for item in loaded]
    seeds, methods = _protocol(config, [])
    if config and manifest:
        expected_hash = manifest.get("config_hash")
        canonical_hash = hashlib.sha256(json.dumps(config, sort_keys=True, allow_nan=False).encode()).hexdigest()
        if not expected_hash or expected_hash not in {canonical_hash, provenance[0]["sha256"]}:
            issues.append("Manifest config_hash kilitli konfigurasyonla dogrulanamadi")
        rules = config.get("analysis", {})
        if (rules.get("behavior_margins") != _BEHAVIOR_THRESHOLDS or
                rules.get("behavior_consistent_seeds") != 4 or
                rules.get("representation_excess_margin") != 0.02 or
                rules.get("representation_consistent_seeds") != 4 or
                rules.get("clean_accuracy_comparability_margin") != 0.02):
            issues.append("Kilitli analiz esikleri P5 sozlesmesiyle uyusmuyor; final karar engellendi")
        if config.get("representations", {}).get("primary") != "stage2" or config.get("representations", {}).get("primary_layout") != "spatial":
            issues.append("Kilitli temsil endpoint/layout stage2/spatial degil")
    rows, eligible = _validated_runs(config, manifest, evaluations, issues)
    behavior = _behavior_summary(rows, seeds, methods)
    representation = _representation_summary(representations, eligible, seeds, issues)
    summary = {"schema_version": 1, "generated_at": datetime.now(timezone.utc).isoformat(),
               "experiment": config.get("experiment"), "config_hash": manifest.get("config_hash"),
               "expected_seeds": seeds, "expected_methods": methods, "expected_runs": 25,
               "completed_training_runs": sum(row["final_training_complete"] for row in rows),
               "complete_evaluation_runs": sum(row["evaluation_complete"] for row in rows),
               "runs": rows, "behavior": behavior, "representations": representation,
               "resources": _resource_summary(rows), "environment": manifest.get("environment"),
               "profile": manifest.get("profile"), "source_artifacts": provenance,
               "issues": issues, "figures": [], "bundle": "final_review_bundle.zip"}
    summary["decision"] = _decision(manifest, rows, behavior, representation, issues)
    try:
        summary["figures"] = _figures(root, summary)
    except ImportError as error:
        issues.append(f"Figur bagimliligi yok: {error}")
    # A running writer may replace a source after it was read; prevent a mixed final verdict.
    for source in provenance:
        if source["status"] == "read":
            path = root / source["path"]
            if not path.is_file() or _sha256(path) != source["sha256"]:
                issues.append(f"Rapor uretilirken kaynak degisti: {source['path']}; tekrar raporlayin")
    summary["decision"] = _decision(manifest, rows, behavior, representation, issues)
    summary["recommendation"] = summary["decision"]["recommendation"]
    summary = _jsonable(summary)
    _write_json(root / "outputs/final_summary.json", summary)
    _write_text(root / "outputs/final_metrics.csv", _metrics_csv(summary))
    _render_reports(root, summary)
    from report_details import supplement_report
    supplement_report(root, summary, config, manifest, representations)
    _write_json(root / "outputs/final_summary.json", summary)
    members = ["FINAL_REPORT_TR.md", "FINAL_HANDOFF_TR.md", "LITERATURE_NOTES_TR.md", "analysis.py",
               "outputs/final_summary.json", "outputs/final_metrics.csv"]
    members += [source["path"] for source in provenance if source["status"] == "read"]
    members += summary["figures"]
    members += ["FINAL_PROTOCOL.md", "outputs/data_audit.json", "outputs/technical_tests.json",
                "outputs/unit_tests.txt", "outputs/profile.json", "outputs/budget_ledger.jsonl",
                "outputs/final_test_audit.json", "outputs/development_behavior.json", "README.md"]
    members += [str(path.relative_to(root)) for path in sorted((root / "config").glob("*.json"))]
    members += [str(path.relative_to(root)) for path in sorted((root / "figures").glob("*.png"))]
    members = list(dict.fromkeys(members))
    fd, temporary = tempfile.mkstemp(prefix="final_review_bundle.", suffix=".zip", dir=root)
    os.close(fd)
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            for relative in members:
                path = root / relative
                if path.is_file():
                    bundle.write(path, relative)
        os.replace(temporary, root / summary["bundle"])
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CIFAR-100 P5: kayitli sonuclardan final/durum raporu; egitim yapmaz")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    result = build_report(args.root)
    print(json.dumps({"status": result["decision"]["manifest_status"],
                      "verdict": result["decision"]["verdict"], "recommendation": result["recommendation"],
                      "completed_training_runs": result["completed_training_runs"],
                      "complete_evaluation_runs": result["complete_evaluation_runs"]}, ensure_ascii=False))
