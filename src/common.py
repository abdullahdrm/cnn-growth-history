"""Durable experiment metadata; no imports from historical experiment projects."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch

SOURCE_ROOT = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("CNN_GROWTH_RUN_ROOT", str(SOURCE_ROOT.parent))).resolve()
METHODS = ["PROGRESSIVE_P5", "ONE_SHOT_P5", "DEEP_FROM_START_RANDOM",
           "DEEP_FROM_START_ZERORES", "SHALLOW_CONTINUE"]


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def json_digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    temp.replace(path)


def read_json(path):
    return json.loads(Path(path).read_text())


def cpu_copy(obj):
    if isinstance(obj, torch.Tensor):
        return obj.detach().cpu().clone()
    if isinstance(obj, dict):
        return {k: cpu_copy(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [cpu_copy(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(cpu_copy(v) for v in obj)
    return obj


def save_torch(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    with temp.open("wb") as f:
        torch.save(cpu_copy(obj), f)
        f.flush()
        os.fsync(f.fileno())
    temp.replace(path)


def sync(device):
    if torch.device(device).type == "mps":
        torch.mps.synchronize()


def environment(device):
    import torchvision
    return {
        "timestamp": now(), "python": platform.python_version(),
        "torch": torch.__version__, "torchvision": torchvision.__version__,
        "numpy": np.__version__, "backend": str(device), "dtype": "float32",
        "threads": torch.get_num_threads(), "mps_available": torch.backends.mps.is_available(),
        "silent_backend_fallback": False,
        "dependency_policy": "Independent environment installed from requirements.txt",
    }


def ledger(event, seconds, cpu_seconds, **details):
    path = ROOT / "outputs/budget_ledger.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {"timestamp": now(), "event": event, "wall_seconds": seconds,
           "cpu_process_seconds": cpu_seconds, **details}
    with path.open("a") as f:
        f.write(json.dumps(row, allow_nan=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def code_hashes():
    return {str(p.relative_to(SOURCE_ROOT)): digest(p) for p in sorted(SOURCE_ROOT.glob("*.py"))}
