"""CPU float64 representation metrics and post-training prediction helpers.

The caller owns checkpoint loading and the all-25-COMPLETE test-data gate. This
module never loads a dataset or imports the trainer. Probe factories must replay
all 2,500 CLEAN images in the same order. Each image is one CKA observation;
spatial coordinates are feature columns, never extra observations.
"""

from __future__ import annotations

from collections.abc import Mapping
from contextlib import contextmanager
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import tempfile

import numpy as np
from scipy.optimize import linear_sum_assignment
import torch


ENDPOINTS = ("stem", "stage1", "stage2", "stage3", "stage4", "gap")
CONDITIONS = ("CLEAN", "ALIGNED", "INDEPENDENT", "WRONG")


def _numpy(value, dtype=None):
    if isinstance(value, torch.Tensor):
        value = value.detach().cpu()
        if dtype == np.float64:
            value = value.to(torch.float64)
        value = value.numpy()
    return np.asarray(value, dtype=dtype)


def feature_rows(features, layout="spatial"):
    """Return N x D float64 CPU rows; GAP averages spatial dimensions only."""
    x = _numpy(features, np.float64)
    if x.ndim < 2 or not all(x.shape):
        raise ValueError("features must have nonempty image and feature dimensions")
    if layout in ("spatial", "flat"):
        return x.reshape(x.shape[0], -1)
    if layout == "gap":
        return x.mean(axis=tuple(range(2, x.ndim))) if x.ndim > 2 else x
    raise ValueError("layout must be spatial or gap")


def center_gram(gram):
    """Compute H K H without constructing H; the input is never mutated."""
    k = _numpy(gram, np.float64)
    if k.ndim != 2 or k.shape[0] != k.shape[1] or k.shape[0] < 2:
        raise ValueError("Gram must be square with at least two image rows")
    if not np.isfinite(k).all():
        raise ValueError("Gram must be finite")
    row_mean = k.mean(axis=1, keepdims=True)
    column_mean = k.mean(axis=0, keepdims=True)
    result = k.copy()
    result -= row_mean
    result -= column_mean
    result += float(row_mean.mean())
    return result


def centered_gram_from_features(features, layout="spatial", *, feature_block_size=2048):
    """Return (centered linear Gram, Frobenius norm), using bounded CPU blocks.

    Centering feature columns before multiplication is algebraically HXX'H and
    avoids cancellation from a large shared feature offset. A feature memmap is
    read in blocks; neither a D x D covariance nor all endpoints are retained.
    """
    x = feature_rows(features, layout)
    if x.shape[0] < 2 or feature_block_size < 1:
        raise ValueError("need at least two images and a positive block size")
    gram = np.zeros((x.shape[0], x.shape[0]), dtype=np.float64)
    for start in range(0, x.shape[1], feature_block_size):
        block = np.array(x[:, start:start + feature_block_size], copy=True)
        if not np.isfinite(block).all():
            raise ValueError("features must be finite")
        # Subtracting a reference row makes identical rows exactly zero.
        block -= block[0].copy()
        block -= block.mean(axis=0, keepdims=True)
        gram += block @ block.T
    if not np.isfinite(gram).all():
        raise ValueError("feature magnitudes overflow the float64 Gram")
    return gram, float(np.linalg.norm(gram, "fro"))


def cka_from_grams(left, right, *, eps=1e-12):
    """Biased centered linear CKA from already-centered Gram matrices.

    Zero norms are undefined, even for self-comparison. Normalization precedes
    norm products, preserving CKA under small or large isotropic rescalings.
    ``eps`` bounds roundoff of the final similarity, not an absolute scale test.
    """
    a, b = _numpy(left, np.float64), _numpy(right, np.float64)
    if a.ndim != 2 or a.shape[0] < 2 or a.shape[0] != a.shape[1] or a.shape != b.shape:
        raise ValueError("centered Grams must have the same N x N shape, N >= 2")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("centered Grams must be finite")
    if eps < 0:
        raise ValueError("eps must be nonnegative")
    scales = [float(np.max(np.abs(k))) for k in (a, b)]
    if min(scales) == 0:
        reason = "zero_centered_gram_" + ("both" if max(scales) == 0 else "a" if scales[0] == 0 else "b")
        return {"cka": None, "D": None, "degenerate": True, "reason": reason}
    # Work in row blocks so comparisons need only the two mapped input Grams.
    aa = bb = ab = 0.0
    for start in range(0, len(a), 256):
        x = a[start:start + 256] / scales[0]
        y = b[start:start + 256] / scales[1]
        aa += float(np.einsum("ij,ij->", x, x))
        bb += float(np.einsum("ij,ij->", y, y))
        ab += float(np.einsum("ij,ij->", x, y))
    cka = ab / math.sqrt(aa) / math.sqrt(bb)
    if not -eps <= cka <= 1 + eps:
        raise ValueError("inputs are not compatible centered positive-semidefinite Grams")
    cka = float(np.clip(cka, 0, 1))
    return {"cka": cka, "D": 1 - cka, "degenerate": False, "reason": None}


def linear_cka_gram(left, right, layout="spatial", *, eps=1e-12):
    a, _ = centered_gram_from_features(left, layout)
    b, _ = centered_gram_from_features(right, layout)
    return cka_from_grams(a, b, eps=eps)


def linear_cka_direct_small(left, right, layout="spatial"):
    """Independent feature-space reference for small test matrices only."""
    a, b = feature_rows(left, layout).copy(), feature_rows(right, layout).copy()
    if len(a) != len(b) or len(a) < 2:
        raise ValueError("feature image row counts must match and be at least two")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("features must be finite")
    a -= a.mean(axis=0, keepdims=True)
    b -= b.mean(axis=0, keepdims=True)
    na, nb = float(np.linalg.norm(a.T @ a)), float(np.linalg.norm(b.T @ b))
    if na == 0 or nb == 0:
        return None
    return float(np.linalg.norm(a.T @ b) ** 2 / na / nb)


def top_pc_from_gram(gram, *, method="power", iterations=50, seed=0):
    """Top-PC variance fraction; power iteration is explicitly approximate."""
    k = _numpy(gram, np.float64)
    if k.ndim != 2 or len(k) < 2 or k.shape[0] != k.shape[1] or not np.isfinite(k).all():
        raise ValueError("Gram must be a finite square matrix with N >= 2")
    if method not in ("power", "exact") or iterations < 1:
        raise ValueError("method must be power/exact, iterations must be positive")
    result = {"top_pc_variance_fraction": None, "top_pc_method": method,
              "top_pc_approximate": method == "power",
              "top_pc_iterations": iterations if method == "power" else None,
              "top_pc_seed": seed if method == "power" else None,
              "top_pc_relative_residual": None, "degenerate": False, "reason": None}
    trace = float(np.trace(k))
    if trace <= 0:
        return {**result, "degenerate": True, "reason": "zero_centered_variance"}
    if method == "exact":
        eigenvalue = float(np.linalg.eigvalsh(k)[-1])
    else:
        vector = np.random.default_rng(seed).normal(size=len(k))
        vector -= vector.mean()
        vector /= np.linalg.norm(vector)
        for _ in range(iterations):
            product = k @ vector
            length = float(np.linalg.norm(product))
            if length == 0:
                return {**result, "degenerate": True, "reason": "power_iteration_null_start"}
            vector = product / length
        product = k @ vector
        eigenvalue = float(vector @ product)
        result["top_pc_relative_residual"] = float(np.linalg.norm(product - eigenvalue * vector) / trace)
    result["top_pc_variance_fraction"] = float(np.clip(eigenvalue / trace, 0, 1))
    return result


def signed_filter_hungarian(weights_a, weights_b, *, eps=1e-12):
    """Match output filters by maximum SIGNED cosine, never absolute cosine."""
    a, b = _numpy(weights_a, np.float64), _numpy(weights_b, np.float64)
    if a.ndim < 2 or b.ndim != a.ndim or a.shape[1:] != b.shape[1:] or not a.size or not b.size:
        raise ValueError("filters must have compatible nonempty input dimensions")
    a, b = a.reshape(a.shape[0], -1), b.reshape(b.shape[0], -1)
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("filters must be finite")
    na, nb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1)
    result = {"mean_signed_cosine": None, "median_signed_cosine": None,
              "min_signed_cosine": None, "max_signed_cosine": None,
              "assign_rows": [], "assign_cols": [], "matched_cosines": [],
              "near_zero_filters_a": int((na <= eps).sum()),
              "near_zero_filters_b": int((nb <= eps).sum()),
              "n_filters_a": len(a), "n_filters_b": len(b),
              "mean_norm_a": float(na.mean()), "mean_norm_b": float(nb.mean()),
              "degenerate": False, "reason": None}
    if np.any(na <= eps) or np.any(nb <= eps):
        return {**result, "degenerate": True, "reason": "near_zero_filter_norm"}
    cosine = np.clip((a / na[:, None]) @ (b / nb[:, None]).T, -1, 1)
    rows, columns = linear_sum_assignment(-cosine)
    matched = cosine[rows, columns]
    return {**result, "mean_signed_cosine": float(matched.mean()),
            "median_signed_cosine": float(np.median(matched)),
            "min_signed_cosine": float(matched.min()), "max_signed_cosine": float(matched.max()),
            "assign_rows": rows.tolist(), "assign_cols": columns.tolist(),
            "matched_cosines": matched.tolist()}


def stem_filter_similarity(model_a, model_b, *, eps=1e-12):
    """The CIFAR ResNet stem convolution is model.conv1."""
    return signed_filter_hungarian(model_a.conv1.weight, model_b.conv1.weight, eps=eps)


@contextmanager
def _evaluation_mode(model):
    modes = [(module, module.training) for module in model.modules()]
    model.eval()
    try:
        with torch.inference_mode():
            yield
    finally:
        for module, training in modes:
            module.training = training


def _device(model, device):
    if device is not None:
        return torch.device(device)
    tensors = itertools.chain(model.parameters(), model.buffers())
    return next(tensors, torch.empty(0)).device


def _batch(batch, offset):
    """Accept (images, targets[, sample_ids]) or named batch dictionaries."""
    if hasattr(batch, "images") and hasattr(batch, "fine_labels"):
        images, targets, ids = batch.images, batch.fine_labels, batch.indices
    elif isinstance(batch, Mapping):
        images = batch.get("images", batch.get("x"))
        targets = batch.get("targets", batch.get("fine"))
        ids = batch.get("sample_ids", batch.get("ids"))
    else:
        if len(batch) not in (2, 3):
            raise ValueError("batches must be (images, targets[, sample_ids])")
        images, targets = batch[:2]
        ids = batch[2] if len(batch) == 3 else None
    if images is None or targets is None:
        raise ValueError("each batch needs images and targets")
    images = images if isinstance(images, torch.Tensor) else torch.as_tensor(images)
    y = _numpy(targets)
    if images.ndim < 2 or len(images) == 0 or y.shape != (len(images),) or y.dtype.kind not in "iu":
        raise ValueError("batch targets must be a nonempty integer vector matching images")
    ids = np.arange(offset, offset + len(y)) if ids is None else _numpy(ids)
    if ids.shape != y.shape or ids.dtype.kind not in "iuUS":
        raise ValueError("sample_ids must be an integer or string vector matching images")
    return images, y.astype(np.int64, copy=False), ids


def _write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as handle:
            json.dump(value, handle, indent=2, allow_nan=False)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _save_array(path, **arrays):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            if path.suffix == ".npy":
                np.save(handle, arrays["gram"], allow_pickle=False)
            else:
                np.savez_compressed(handle, **arrays)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def collect_probe_snapshot(model, batch_factory, path, *, device=None,
                           expected_count=2500, endpoints=ENDPOINTS,
                           layouts=("spatial", "gap"), feature_block_size=2048,
                           top_pc_method="power", top_pc_iterations=50):
    """Collect all CLEAN probe rows, one endpoint at a time, then cache Grams.

    ``batch_factory()`` must replay deterministic (images, targets, sample_ids)
    batches. ``model.forward_features(x, capture=(endpoint,))`` returns
    ``(pooled, feature_dict)``. Temporary float64 feature memmaps are removed
    after each endpoint. The returned manifest contains paths and diagnostics,
    never feature tensors or Gram arrays. A snapshot.json is published last.

    The production count is 2500. A different explicit count is useful for
    synthetic technical tests; there is no automatic subset/memory fallback.
    """
    if not callable(batch_factory) or expected_count < 2:
        raise ValueError("a replayable factory and at least two expected images are required")
    endpoints, layouts = tuple(endpoints), tuple(layouts)
    if not endpoints or len(set(endpoints)) != len(endpoints) or set(endpoints) - set(ENDPOINTS):
        raise ValueError("endpoints must be unique known endpoint names")
    if not layouts or len(set(layouts)) != len(layouts) or set(layouts) - {"spatial", "gap"}:
        raise ValueError("layouts must be unique spatial/gap names")
    path = Path(path).resolve()
    path.mkdir(parents=True, exist_ok=True)
    if (path / "snapshot.json").exists():
        raise FileExistsError(f"snapshot already complete: {path}")
    device = _device(model, device)
    manifest = {"schema_version": 1, "path": str(path), "condition": "CLEAN",
                "n": expected_count, "dtype": "float64", "device": "cpu",
                "estimator": "biased_centered_linear_gram_cka_image_rows",
                "representations": []}
    reference = None
    with _evaluation_mode(model):
        for endpoint in endpoints:
            with tempfile.TemporaryDirectory(prefix=".probe-features-", dir=path) as temporary:
                features = None
                targets, sample_ids = [], []
                digest = hashlib.sha256()
                offset = 0
                shape = None
                try:
                    for batch in batch_factory():
                        if isinstance(batch, Mapping) and batch.get("condition", "CLEAN") != "CLEAN":
                            raise ValueError("probe snapshots require CLEAN images")
                        images, y, ids = _batch(batch, offset)
                        stop = offset + len(images)
                        if stop > expected_count:
                            raise ValueError("probe exceeds expected_count; truncation is forbidden")
                        raw = images.detach().cpu().contiguous().numpy()
                        for row in raw:
                            digest.update(str((row.shape, row.dtype.str)).encode("ascii"))
                            digest.update(row.tobytes())
                        pooled, captured = model.forward_features(images.to(device), capture=(endpoint,))
                        activation = captured[endpoint].detach().cpu().to(dtype=torch.float64).numpy()
                        if len(activation) != len(images) or activation.ndim < 2 or not np.isfinite(activation).all():
                            raise ValueError("invalid probe activation")
                        if features is None:
                            shape = activation.shape[1:]
                            features = np.lib.format.open_memmap(
                                Path(temporary) / "features.npy", mode="w+", dtype=np.float64,
                                shape=(expected_count, *shape))
                        if activation.shape[1:] != shape:
                            raise ValueError("endpoint feature shape changed between batches")
                        features[offset:stop] = activation
                        targets.extend(y.tolist())
                        sample_ids.extend(ids.tolist())
                        offset = stop
                        del activation, captured, pooled, images, raw, batch
                    if offset != expected_count:
                        raise ValueError(f"probe has {offset} images, expected {expected_count}; no subset fallback")
                    if len(set(sample_ids)) != expected_count:
                        raise ValueError("duplicate probe sample IDs")
                    identity = (sample_ids, targets, digest.hexdigest())
                    if reference is None:
                        reference = identity
                        manifest.update(sample_ids=sample_ids, targets=targets, input_sha256=identity[2])
                    elif identity != reference:
                        raise ValueError("probe factory changed image order, targets, or CLEAN pixels between endpoints")
                    features.flush()
                    for layout in layouts:
                        gram, norm = centered_gram_from_features(features, layout, feature_block_size=feature_block_size)
                        stats = top_pc_from_gram(gram, method=top_pc_method, iterations=top_pc_iterations)
                        filename = f"{endpoint}_{layout}.npy"
                        _save_array(path / filename, gram=gram)
                        manifest["representations"].append({
                            "endpoint": endpoint, "layout": layout, "n": expected_count,
                            "feature_shape": list(shape), "gram_path": filename,
                            "gram_frobenius_norm": norm, **stats})
                        del gram
                finally:
                    if features is not None:
                        features._mmap.close()
                        del features
    manifest["status"] = "COMPLETE"
    _write_json(path / "snapshot.json", manifest)
    return manifest


collect_probe = collect_probe_snapshot


def compare_probe_snapshots(left, right, *, a=None, b=None):
    """Return a,b,endpoint,layout,cka,D rows, loading just one Gram pair at a time."""
    def read(value):
        if isinstance(value, Mapping):
            return value
        path = Path(value)
        return json.loads((path / "snapshot.json" if path.is_dir() else path).read_text())

    left, right = read(left), read(right)
    if left.get("status") != "COMPLETE" or right.get("status") != "COMPLETE":
        raise ValueError("both probe snapshots must be COMPLETE")
    for key in ("condition", "n", "sample_ids", "targets", "input_sha256"):
        if left[key] != right[key]:
            raise ValueError(f"probe snapshot {key} differs; unpaired CKA is forbidden")
    la = {(row["endpoint"], row["layout"]): row for row in left["representations"]}
    rb = {(row["endpoint"], row["layout"]): row for row in right["representations"]}
    if la.keys() != rb.keys():
        raise ValueError("snapshot endpoint/layout sets differ")
    results = []
    for endpoint, layout in la:
        grams = []
        try:
            for snapshot, row in ((left, la[endpoint, layout]), (right, rb[endpoint, layout])):
                grams.append(np.load(Path(snapshot["path"]) / row["gram_path"], mmap_mode="r", allow_pickle=False))
            results.append({"a": a or left["path"], "b": b or right["path"],
                            "endpoint": endpoint, "layout": layout, **cka_from_grams(*grams)})
        finally:
            for gram in grams:
                gram._mmap.close()
    return results


def _probabilities(value):
    p = _numpy(value, np.float64)
    if p.ndim != 2 or p.shape[0] == 0 or p.shape[1] < 2 or not np.isfinite(p).all():
        raise ValueError("probabilities must be finite nonempty N x C, C >= 2")
    if np.any(p < 0) or np.any(p > 1) or not np.allclose(p.sum(axis=1), 1, rtol=1e-6, atol=1e-8):
        raise ValueError("probability rows must sum to one and lie in [0, 1]")
    return p


def _targets(targets, n, classes):
    y = _numpy(targets)
    if y.shape != (n,) or y.dtype.kind not in "iu" or np.any(y < 0) or np.any(y >= classes):
        raise ValueError("targets must be N integer class IDs in range")
    return y.astype(np.int64, copy=False)


def _classification(probabilities, targets, log_probabilities=None):
    p = _probabilities(probabilities)
    y = _targets(targets, *p.shape)
    true_probabilities = p[np.arange(len(y)), y]
    if log_probabilities is not None:
        ce = float(-log_probabilities[np.arange(len(y)), y].mean())
    else:
        ce = float(-np.log(true_probabilities).mean()) if np.all(true_probabilities > 0) else None
    accuracy = float((p.argmax(axis=1) == y).mean())
    return {"n": len(y), "accuracy": accuracy, "cross_entropy": ce,
            "cross_entropy_undefined_reason": "zero_true_class_probability" if ce is None else None}


def evaluate_model(model, eval_iterator, *, device=None, outputpath=None):
    """Predict an explicit iterator; return CPU arrays and optional .npz archive.

    Archives contain sample_ids, targets, logits, probabilities, predictions.
    Log-softmax is computed on CPU in float64, including cross-entropy, so small
    true-class probabilities do not silently saturate the reported loss.
    """
    device = _device(model, device)
    logits, targets, sample_ids = [], [], []
    offset = 0
    with _evaluation_mode(model):
        for batch in eval_iterator:
            images, y, ids = _batch(batch, offset)
            prediction = _numpy(model(images.to(device)), np.float64)
            if prediction.ndim != 2 or len(prediction) != len(y) or not np.isfinite(prediction).all():
                raise ValueError("model logits must be finite N x C")
            logits.append(prediction)
            targets.append(y)
            sample_ids.append(ids)
            offset += len(y)
    if not offset:
        raise ValueError("evaluation iterator is empty")
    logits, targets, sample_ids = np.concatenate(logits), np.concatenate(targets), np.concatenate(sample_ids)
    if len(np.unique(sample_ids)) != len(sample_ids):
        raise ValueError("duplicate evaluation sample IDs")
    shifted = logits - logits.max(axis=1, keepdims=True)
    log_probs = shifted - np.log(np.exp(shifted).sum(axis=1, keepdims=True))
    probabilities = np.exp(log_probs)
    arrays = {"sample_ids": sample_ids, "targets": targets, "logits": logits,
              "probabilities": probabilities, "predictions": probabilities.argmax(axis=1)}
    result = {"metrics": _classification(probabilities, targets, log_probs), **arrays}
    if outputpath is not None:
        outputpath = Path(outputpath)
        if outputpath.suffix != ".npz":
            raise ValueError("prediction outputpath must end in .npz")
        _save_array(outputpath, **arrays)
        result["prediction_path"] = str(outputpath.resolve())
    return result


def behavior_from_probabilities(probabilities_by_condition, targets, fine_to_coarse, *, wrong_coarse=None):
    """Paired cue metrics on identical, already-aligned image rows.

    G_wrong = acc(ALIGNED)-acc(WRONG); G_clean = acc(CLEAN)-acc(WRONG).
    S_true is mean absolute true-class probability change ALIGNED versus WRONG.
    Attraction is the fraction of WRONG predictions in the wrong cue superclass.
    Probability gain toward that superclass and signed true-probability change
    are also retained, with every definition in the returned record.
    """
    if set(probabilities_by_condition) != set(CONDITIONS):
        raise ValueError("exactly CLEAN, ALIGNED, INDEPENDENT, WRONG are required")
    probs = {key: _probabilities(probabilities_by_condition[key]) for key in CONDITIONS}
    shape = probs["CLEAN"].shape
    if any(p.shape != shape for p in probs.values()):
        raise ValueError("all conditions must have identical N x C shapes")
    y = _targets(targets, *shape)
    mapping = _numpy(fine_to_coarse)
    if mapping.shape != (shape[1],) or mapping.dtype.kind not in "iu" or np.any(mapping < 0):
        raise ValueError("fine_to_coarse must map every fine class to a nonnegative coarse ID")
    coarse_ids = np.unique(mapping)
    if len(coarse_ids) < 2 or not np.array_equal(coarse_ids, np.arange(len(coarse_ids))):
        raise ValueError("coarse IDs must be contiguous and include at least two superclasses")
    coarse = mapping[y]
    wrong = (coarse + 1) % len(coarse_ids) if wrong_coarse is None else _targets(wrong_coarse, len(y), len(coarse_ids))
    if np.any(wrong == coarse):
        raise ValueError("WRONG cue must differ from the true superclass on every image")
    row = np.arange(len(y))
    pa, pw = probs["ALIGNED"], probs["WRONG"]
    conditions = {key: _classification(probs[key], y) for key in CONDITIONS}
    mask = mapping[None, :] == wrong[:, None]
    attraction = {key: float((mapping[p.argmax(axis=1)] == wrong).mean()) for key, p in probs.items()}
    return {"n": len(y), "conditions": conditions,
            "G_wrong": conditions["ALIGNED"]["accuracy"] - conditions["WRONG"]["accuracy"],
            "G_clean": conditions["CLEAN"]["accuracy"] - conditions["WRONG"]["accuracy"],
            "S_true": float(np.abs(pa[row, y] - pw[row, y]).mean()),
            "signed_true_probability_change": float((pa[row, y] - pw[row, y]).mean()),
            "flip_rate": float((pa.argmax(axis=1) != pw.argmax(axis=1)).mean()),
            "wrong_superclass_attraction": attraction["WRONG"],
            "wrong_superclass_attraction_by_condition": attraction,
            "wrong_superclass_probability_gain": float(((pw - pa) * mask).sum(axis=1).mean()),
            "definitions": {
                "G_wrong": "accuracy(ALIGNED) - accuracy(WRONG)",
                "G_clean": "accuracy(CLEAN) - accuracy(WRONG)",
                "S_true": "mean(abs(p_true(ALIGNED) - p_true(WRONG)))",
                "flip_rate": "mean(argmax(ALIGNED) != argmax(WRONG))",
                "wrong_superclass_attraction": "mean(coarse(argmax(WRONG)) == wrong_cue)",
                "wrong_superclass_probability_gain": "mean(P_wrong_cue(WRONG) - P_wrong_cue(ALIGNED))"}}


def evaluate_behavior(model, batches_by_condition, fine_to_coarse, savepath=None, *, device=None):
    """Evaluate four explicit iterators/factories and save per-image probabilities.

    ``savepath`` is a directory, normally outputs/predictions/<checkpoint>.
    Conditions are aligned to CLEAN by their complete sample-ID sets, never by
    intersection. Return a JSON-safe record; prediction arrays stay in .npz.
    """
    if set(batches_by_condition) != set(CONDITIONS):
        raise ValueError("exactly CLEAN, ALIGNED, INDEPENDENT, WRONG are required")
    evaluations = {}
    for condition in CONDITIONS:
        batches = batches_by_condition[condition]
        output = Path(savepath) / f"{condition}.npz" if savepath is not None else None
        evaluations[condition] = evaluate_model(model, batches() if callable(batches) else batches,
                                                device=device, outputpath=output)
    clean = evaluations["CLEAN"]
    probabilities = {}
    for condition, result in evaluations.items():
        if result["sample_ids"].dtype.kind in "iu" and clean["sample_ids"].dtype.kind not in "iu":
            raise ValueError("condition sample ID types differ")
        lookup = {key: index for index, key in enumerate(result["sample_ids"].tolist())}
        if set(lookup) != set(clean["sample_ids"].tolist()):
            raise ValueError("condition sample ID sets differ; partial intersections are forbidden")
        order = np.asarray([lookup[key] for key in clean["sample_ids"].tolist()])
        if not np.array_equal(result["targets"][order], clean["targets"]):
            raise ValueError("targets differ for the same sample IDs")
        probabilities[condition] = result["probabilities"][order]
    summary = behavior_from_probabilities(probabilities, clean["targets"], fine_to_coarse)
    summary["conditions"] = {condition: result["metrics"] for condition, result in evaluations.items()}
    summary["prediction_paths"] = {condition: result.get("prediction_path") for condition, result in evaluations.items()}
    if savepath is not None:
        _write_json(Path(savepath) / "behavior.json", summary)
    return summary
