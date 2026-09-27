"""Train-isolated CIFAR100 loading and exactly replayable, cued batches.

The official archive and member MD5s below are from torchvision's CIFAR100:
https://github.com/pytorch/vision/blob/main/torchvision/datasets/cifar.py
We deliberately do not instantiate that dataset: its integrity check opens test
even with train=True. Preparation extracts only train/meta; test remains sealed
until the caller attests that ALL training has completed.

Typical training use::

    data = load_training_data(root, split_seed=0)
    plan = make_epoch_plan(data, seed=7, epoch=0, batch_size=128)
    batches = iter_batches(data, plan, device="cpu")
    for batch in batches:
        # Update the model, then save batches.state_dict() with the model/optimizer.
        ...

No loading, downloading, filesystem writes, or global RNG draws occur on import.
"""

from __future__ import annotations

import hashlib
import json
import pickle
import shutil
import tarfile
import tempfile
import urllib.request
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from typing import Any, Iterator, Mapping

import numpy as np
import torch


SOURCE_URL = "https://www.cs.toronto.edu/~kriz/cifar-100-python.tar.gz"
SOURCE_REFERENCE = "https://github.com/pytorch/vision/blob/main/torchvision/datasets/cifar.py"
ARCHIVE_NAME = "cifar-100-python.tar.gz"
ARCHIVE_MD5 = "eb9058c3a382ffc7106e4002c42a8d85"
BASE_FOLDER = "cifar-100-python"
TRAIN_MD5 = "16019d7e3df5f24257cddd939b257f8d"
META_MD5 = "7973b15100ade9c7d40fb424638fde48"
TEST_MD5 = "f0ef6b0ae62326f3e7ffdfab6717acfc"
MEAN = (0.5071, 0.4867, 0.4408)
STD = (0.2675, 0.2565, 0.2761)
SPLIT_COUNTS = {"train": 425, "dev": 50, "probe": 25}
TRAIN_CORRELATION = 0.9
PLAN_VERSION = 1

# Fixed protocol palette: RGB bytes, one distinct color per superclass.
CUE_COLORS = (
    (230, 25, 75), (60, 180, 75), (255, 225, 25), (0, 130, 200),
    (245, 130, 48), (145, 30, 180), (70, 240, 240), (240, 50, 230),
    (210, 245, 60), (250, 190, 212), (0, 128, 128), (220, 190, 255),
    (170, 110, 40), (255, 250, 200), (128, 0, 0), (170, 255, 195),
    (128, 128, 0), (255, 215, 180), (0, 0, 128), (128, 128, 128),
)
CUE_MODES = ("correlated", "aligned", "independent", "wrong", "none")
_SPLIT_IDS = {"train": 0, "dev": 1, "probe": 2, "test": 3}
_STREAM_IDS = {"split": 10, "probe": 11, "order": 20, "aug": 30, "cue": 40}


class IntegrityError(ValueError):
    """An official source file failed its checksum or schema validation."""


class TestSplitLockedError(PermissionError):
    """The experiment has not declared all training complete."""


def _md5(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _verify(path: Path, expected: str) -> None:
    actual = _md5(path)
    if actual != expected:
        raise IntegrityError(f"MD5 mismatch for {path.name}: {actual} != {expected}")


def _extract_verified_members(root: Path, members: Mapping[str, str]) -> None:
    archive_path = root / ARCHIVE_NAME
    _verify(archive_path, ARCHIVE_MD5)
    with tarfile.open(archive_path, "r:gz") as archive:
        # Select exact, regular members; never extractall or open unrequested data.
        headers = archive.getmembers()
        for name, expected in members.items():
            matches = [item for item in headers if item.name == f"{BASE_FOLDER}/{name}"]
            if len(matches) != 1 or not matches[0].isfile():
                raise IntegrityError(f"Expected one regular archive member: {name}")
            destination = root / BASE_FOLDER / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as output:
                temporary = Path(output.name)
                try:
                    with archive.extractfile(matches[0]) as source:
                        shutil.copyfileobj(source, output)
                    output.flush()
                    _verify(temporary, expected)
                    temporary.replace(destination)
                finally:
                    temporary.unlink(missing_ok=True)


def prepare_cifar100(root: str | Path, *, download: bool = False) -> dict[str, Any]:
    """Verify train/meta, optionally obtaining the official MD5-checked archive.

    A cached archive may be unpacked even with download=False. No test member is
    extracted, hashed, decoded, or consulted. Existing corrupt files raise an
    error; they are not silently replaced by a new download.
    """
    root = Path(root)
    members = {"train": TRAIN_MD5, "meta": META_MD5}
    missing = {}
    for name, checksum in members.items():
        path = root / BASE_FOLDER / name
        if path.is_file():
            _verify(path, checksum)
        else:
            missing[name] = checksum
    if missing:
        archive_path = root / ARCHIVE_NAME
        if not archive_path.is_file():
            if not download:
                raise FileNotFoundError(
                    f"Missing CIFAR100 train/meta under {root}; explicitly use download=True to prepare"
                )
            root.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=root, delete=False) as output:
                temporary = Path(output.name)
                try:
                    with urllib.request.urlopen(SOURCE_URL, timeout=60) as response:
                        shutil.copyfileobj(response, output)
                    output.flush()
                    _verify(temporary, ARCHIVE_MD5)
                    temporary.replace(archive_path)
                finally:
                    temporary.unlink(missing_ok=True)
        _extract_verified_members(root, missing)
    return {
        "source_url": SOURCE_URL,
        "source_reference": SOURCE_REFERENCE,
        "archive_md5": ARCHIVE_MD5,
        "train_md5": TRAIN_MD5,
        "meta_md5": META_MD5,
        "train_path": str(root / BASE_FOLDER / "train"),
        "test_opened": False,
    }


def _nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return int(value)


def _rng(seed: int, stream: str, epoch: int = 0, split: str = "train") -> np.random.Generator:
    sequence = np.random.SeedSequence([
        _nonnegative_int(seed, "seed"), _STREAM_IDS[stream],
        _nonnegative_int(epoch, "epoch"), _SPLIT_IDS[split],
    ])
    return np.random.Generator(np.random.PCG64(sequence))


def _int_vector(values: Any, name: str) -> np.ndarray:
    values = np.asarray(values)
    if values.ndim != 1 or values.dtype.kind not in "iu":
        raise ValueError(f"{name} must be a one-dimensional integer array")
    if values.size and values.dtype.kind == "u" and values.max() > np.iinfo(np.int64).max:
        raise ValueError(f"{name} is outside int64 range")
    result = values.astype(np.int64, copy=True)
    result.setflags(write=False)
    return result


def stratified_split(fine_labels: Any, *, seed: int = 0, probe_seed: int | None = None) -> dict[str, np.ndarray]:
    """Partition only the 50,000 training labels, 425/50/25 per fine class."""
    labels = _int_vector(fine_labels, "fine_labels")
    if labels.shape != (50000,) or labels.min() != 0 or labels.max() != 99:
        raise ValueError("Expected exactly 50,000 official training fine labels in [0, 99]")
    if not np.all(np.bincount(labels, minlength=100) == 500):
        raise ValueError("Each training fine class must contain exactly 500 samples")
    generator = _rng(seed, "split")
    probe_generator = _rng(seed if probe_seed is None else probe_seed, "probe")
    pieces: dict[str, list[np.ndarray]] = {name: [] for name in SPLIT_COUNTS}
    for label in range(100):
        indices = probe_generator.permutation(np.flatnonzero(labels == label))
        pieces["probe"].append(indices[:25])
        remaining = generator.permutation(indices[25:])
        pieces["train"].append(remaining[:425])
        pieces["dev"].append(remaining[425:])
    return {name: _int_vector(np.sort(np.concatenate(parts)), name) for name, parts in pieces.items()}


@dataclass(frozen=True)
class CIFAR100Data:
    """Read-only CHW uint8 images and labels from a single official source split.

    Synthetic arrays may be passed directly for auditing. Official loaders also
    enforce source sample counts and fine/coarse class structure.
    """

    images: np.ndarray
    fine_labels: np.ndarray
    coarse_labels: np.ndarray
    splits: Mapping[str, np.ndarray]
    source: str = "train"
    provenance: Mapping[str, Any] = field(default_factory=dict)
    fingerprint: str = field(init=False)

    def __post_init__(self) -> None:
        images = np.asarray(self.images)
        if images.dtype != np.uint8 or images.ndim != 4 or images.shape[1:] != (3, 32, 32):
            raise ValueError("images must be uint8 [N, 3, 32, 32]")
        images = np.ascontiguousarray(images).view()
        images.setflags(write=False)
        fine = _int_vector(self.fine_labels, "fine_labels")
        coarse = _int_vector(self.coarse_labels, "coarse_labels")
        if not len(images) or len(fine) != len(images) or len(coarse) != len(images):
            raise ValueError("Image and label lengths must agree and be nonempty")
        if np.any((fine < 0) | (fine >= 100)) or np.any((coarse < 0) | (coarse >= 20)):
            raise ValueError("Fine/coarse labels must be in [0, 99]/[0, 19]")
        expected = set(SPLIT_COUNTS) if self.source == "train" else {"test"}
        if self.source not in ("train", "test") or set(self.splits) != expected:
            raise ValueError("Training data requires train/dev/probe; test data requires only test")
        splits = {name: _int_vector(indices, name) for name, indices in self.splits.items()}
        combined = np.concatenate(list(splits.values()))
        if not np.array_equal(np.sort(combined), np.arange(len(images))):
            raise ValueError("Splits must be disjoint and cover every source sample exactly once")
        digest = hashlib.sha256(self.source.encode("ascii"))
        for array in (images, fine, coarse):
            digest.update(memoryview(array).cast("B"))
        for name in sorted(splits):
            digest.update(name.encode("ascii"))
            digest.update(splits[name].astype("<i8").tobytes())
        object.__setattr__(self, "images", images)
        object.__setattr__(self, "fine_labels", fine)
        object.__setattr__(self, "coarse_labels", coarse)
        object.__setattr__(self, "splits", splits)
        object.__setattr__(self, "provenance", dict(self.provenance))
        object.__setattr__(self, "fingerprint", digest.hexdigest())


def _load_source(path: Path, expected_md5: str, count_per_class: int) -> tuple[np.ndarray, ...]:
    # Verify the same open file that is decoded, before invoking pickle.
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "md5").hexdigest() != expected_md5:
            raise IntegrityError(f"MD5 mismatch before decoding {path.name}")
        handle.seek(0)
        payload = pickle.load(handle, encoding="latin1")
    if not isinstance(payload, dict):
        raise IntegrityError("CIFAR100 payload must be a dictionary")
    try:
        images = np.asarray(payload["data"])
        fine = _int_vector(payload["fine_labels"], "fine_labels")
        coarse = _int_vector(payload["coarse_labels"], "coarse_labels")
    except (KeyError, ValueError, TypeError) as exc:
        raise IntegrityError("Invalid CIFAR100 payload fields") from exc
    count = count_per_class * 100
    if images.shape != (count, 3072) or images.dtype != np.uint8:
        raise IntegrityError(f"Expected uint8 image matrix [{count}, 3072]")
    if fine.shape != (count,) or coarse.shape != (count,):
        raise IntegrityError("Unexpected label counts")
    if np.any((fine < 0) | (fine >= 100)) or np.any((coarse < 0) | (coarse >= 20)):
        raise IntegrityError("Fine/coarse label outside the official range")
    if not np.all(np.bincount(fine, minlength=100) == count_per_class):
        raise IntegrityError("Unexpected fine-class counts")
    mapping = []
    for label in range(100):
        parents = np.unique(coarse[fine == label])
        if len(parents) != 1:
            raise IntegrityError("Each fine class must map to exactly one coarse class")
        mapping.append(parents[0])
    if not np.all(np.bincount(mapping, minlength=20) == 5):
        raise IntegrityError("Each coarse class must contain exactly five fine classes")
    return images.reshape(count, 3, 32, 32), fine, coarse


def load_training_data(
    root: str | Path, *, split_seed: int = 0, probe_seed: int | None = None,
) -> CIFAR100Data:
    """Load verified train only. Never downloads and never consults test."""
    provenance = prepare_cifar100(root, download=False)
    images, fine, coarse = _load_source(Path(root) / BASE_FOLDER / "train", TRAIN_MD5, 500)
    provenance["split_seed"] = _nonnegative_int(split_seed, "split_seed")
    provenance["probe_seed"] = split_seed if probe_seed is None else _nonnegative_int(probe_seed, "probe_seed")
    return CIFAR100Data(
        images, fine, coarse, stratified_split(fine, seed=split_seed, probe_seed=probe_seed), provenance=provenance,
    )


def _load_test_data(root: str | Path, *, all_training_complete: bool = False) -> CIFAR100Data:
    """Open test only after the orchestrator attests ALL experiment training is done.

    The gate precedes even path construction/stat calls. This module cannot infer
    the completion of other runs; the caller owns that experiment-wide decision.
    """
    if all_training_complete is not True:
        raise TestSplitLockedError("Official test is sealed until all training is complete")
    root = Path(root)
    path = root / BASE_FOLDER / "test"
    if not path.is_file():
        _extract_verified_members(root, {"test": TEST_MD5})
    images, fine, coarse = _load_source(path, TEST_MD5, 100)
    return CIFAR100Data(
        images, fine, coarse, {"test": np.arange(len(fine))}, source="test",
        provenance={"source_url": SOURCE_URL, "test_md5": TEST_MD5, "test_opened": True},
    )


def _state_digest(state: Mapping[str, Any]) -> str:
    return hashlib.sha256(json.dumps(state, sort_keys=True, separators=(",", ":")).encode("ascii")).hexdigest()


@dataclass(frozen=True)
class EpochPlan:
    """All intended examples and transformations, independent of batch consumption."""

    split: str
    epoch: int
    batch_size: int
    indices: np.ndarray
    crop_top: np.ndarray
    crop_left: np.ndarray
    flip: np.ndarray
    cue_ids: np.ndarray
    data_fingerprint: str
    cue_mode: str
    augment: bool
    shuffle: bool
    drop_last: bool
    seeds: Mapping[str, int]

    def __post_init__(self) -> None:
        if self.split not in _SPLIT_IDS or self.cue_mode not in CUE_MODES:
            raise ValueError("Unknown split or cue mode")
        _nonnegative_int(self.epoch, "epoch")
        if _nonnegative_int(self.batch_size, "batch_size") == 0:
            raise ValueError("batch_size must be positive")
        for name in ("augment", "shuffle", "drop_last"):
            if not isinstance(getattr(self, name), bool):
                raise ValueError(f"{name} must be a bool")
        if self.split != "train" and self.augment:
            raise ValueError("Random crop/flip is restricted to training")
        for name in ("indices", "crop_top", "crop_left", "cue_ids"):
            object.__setattr__(self, name, _int_vector(getattr(self, name), name))
        flips = np.asarray(self.flip)
        if flips.ndim != 1 or flips.dtype.kind != "b":
            raise ValueError("flip must be a one-dimensional boolean array")
        flips = flips.copy()
        flips.setflags(write=False)
        object.__setattr__(self, "flip", flips)
        size = len(self.indices)
        if any(len(getattr(self, name)) != size for name in ("crop_top", "crop_left", "flip", "cue_ids")):
            raise ValueError("Every planned transform must align with indices")
        if np.any(self.indices < 0) or len(np.unique(self.indices)) != size:
            raise ValueError("Planned indices must be unique and nonnegative")
        for offsets in (self.crop_top, self.crop_left):
            if np.any((offsets < 0) | (offsets > 8)):
                raise ValueError("Crop offsets must be in [0, 8]")
        if not self.augment and (self.flip.any() or self.crop_top.any() or self.crop_left.any()):
            raise ValueError("Unaugmented plans cannot contain crop/flip transforms")
        if self.cue_mode == "none":
            if np.any(self.cue_ids != -1):
                raise ValueError("Uncued plans must use cue id -1")
        elif np.any((self.cue_ids < 0) | (self.cue_ids >= 20)):
            raise ValueError("Cue IDs must be in [0, 19]")
        if set(self.seeds) != {"order", "aug", "cue"}:
            raise ValueError("Expected independent order/aug/cue seeds")
        object.__setattr__(self, "seeds", {name: _nonnegative_int(seed, name) for name, seed in self.seeds.items()})

    @property
    def num_batches(self) -> int:
        size = len(self.indices)
        return size // self.batch_size if self.drop_last else (size + self.batch_size - 1) // self.batch_size

    @property
    def hash(self) -> str:
        """Shared across methods for the same data/config/training seed/epoch."""
        return self.state_dict()["sha256"]

    def state_dict(self) -> dict[str, Any]:
        state = {
            "version": PLAN_VERSION, "split": self.split, "epoch": self.epoch,
            "batch_size": self.batch_size, "data_fingerprint": self.data_fingerprint,
            "cue_mode": self.cue_mode, "augment": self.augment, "shuffle": self.shuffle,
            "drop_last": self.drop_last, "seeds": dict(self.seeds),
        }
        for name in ("indices", "crop_top", "crop_left", "flip", "cue_ids"):
            state[name] = getattr(self, name).tolist()
        state["sha256"] = _state_digest(state)
        return state

    @classmethod
    def from_state_dict(cls, state: Mapping[str, Any]) -> EpochPlan:
        state = dict(state)
        checksum = state.pop("sha256", None)
        if checksum != _state_digest(state):
            raise ValueError("Epoch plan checkpoint checksum mismatch")
        if state.pop("version", None) != PLAN_VERSION:
            raise ValueError("Unsupported epoch plan version")
        # JSON represents empty arrays without dtype information.
        for name in ("indices", "crop_top", "crop_left", "cue_ids"):
            if state[name] == []:
                state[name] = np.empty(0, dtype=np.int64)
        if state["flip"] == []:
            state["flip"] = np.empty(0, dtype=bool)
        return cls(**state)


def make_epoch_plan(
    data: CIFAR100Data, *, split: str = "train", epoch: int = 0, seed: int = 0,
    batch_size: int = 128, cue_mode: str | None = None, augment: bool | None = None,
    shuffle: bool | None = None, drop_last: bool = False,
    order_seed: int | None = None, aug_seed: int | None = None, cue_seed: int | None = None,
) -> EpochPlan:
    """Materialize independently seeded order, crop/flip, and cue streams.

    Defaults: train shuffles and augments with .9 correct coarse cues, otherwise
    uniform among the 19 incorrect colors; dev/probe/test use canonical order,
    no augmentation, and independent uniform draws over all 20 colors. `wrong`
    always means (coarse + 1) % 20. `none` leaves the image uncued.
    """
    if split not in data.splits:
        raise ValueError(f"Split {split!r} is not in {data.source} data")
    _nonnegative_int(seed, "seed")
    _nonnegative_int(epoch, "epoch")
    if _nonnegative_int(batch_size, "batch_size") == 0:
        raise ValueError("batch_size must be positive")
    training = split == "train"
    cue_mode = ("correlated" if training else "independent") if cue_mode is None else cue_mode
    augment = training if augment is None else augment
    shuffle = training if shuffle is None else shuffle
    if cue_mode not in CUE_MODES:
        raise ValueError(f"Unknown cue_mode: {cue_mode}")
    seeds = {
        "order": seed if order_seed is None else order_seed,
        "aug": seed if aug_seed is None else aug_seed,
        "cue": seed if cue_seed is None else cue_seed,
    }
    order_rng = _rng(seeds["order"], "order", epoch, split)
    aug_rng = _rng(seeds["aug"], "aug", epoch, split)
    cue_rng = _rng(seeds["cue"], "cue", epoch, split)
    indices = np.array(data.splits[split], copy=True)
    if shuffle:
        order_rng.shuffle(indices)
    size = len(indices)
    top = aug_rng.integers(0, 9, size=size) if augment else np.zeros(size, dtype=np.int64)
    left = aug_rng.integers(0, 9, size=size) if augment else np.zeros(size, dtype=np.int64)
    flip = aug_rng.random(size) < 0.5 if augment else np.zeros(size, dtype=bool)
    coarse = data.coarse_labels[indices]
    if cue_mode == "correlated":
        correct = cue_rng.random(size) < TRAIN_CORRELATION
        alternative = cue_rng.integers(0, 19, size=size)
        alternative += alternative >= coarse
        cues = np.where(correct, coarse, alternative)
    elif cue_mode == "independent":
        cues = cue_rng.integers(0, 20, size=size)
    elif cue_mode == "wrong":
        cues = (coarse + 1) % 20
    elif cue_mode == "aligned":
        cues = coarse.copy()
    else:
        cues = np.full(size, -1, dtype=np.int64)
    return EpochPlan(
        split, epoch, batch_size, indices, top, left, flip, cues,
        data.fingerprint, cue_mode, augment, shuffle, drop_last, seeds,
    )


def _validate_plan_data(data: CIFAR100Data, plan: EpochPlan) -> None:
    if plan.data_fingerprint != data.fingerprint:
        raise ValueError("Epoch plan belongs to different data or split assignments")
    if plan.split not in data.splits or not np.array_equal(np.sort(plan.indices), np.sort(data.splits[plan.split])):
        raise ValueError("Epoch plan must contain exactly its own split")
    if plan.cue_mode == "wrong" and not np.array_equal(plan.cue_ids, (data.coarse_labels[plan.indices] + 1) % 20):
        raise ValueError("Wrong-cue plan does not match coarse labels")
    if plan.cue_mode == "aligned" and not np.array_equal(plan.cue_ids, data.coarse_labels[plan.indices]):
        raise ValueError("Aligned-cue plan does not match coarse labels")


@dataclass(frozen=True)
class Batch:
    images: torch.Tensor
    fine_labels: torch.Tensor
    coarse_labels: torch.Tensor
    indices: torch.Tensor
    cue_ids: torch.Tensor
    batch_index: int

    @property
    def targets(self) -> torch.Tensor:
        return self.fine_labels


def _render_batch(data: CIFAR100Data, plan: EpochPlan, batch_index: int, device: str | torch.device) -> Batch:
    start = batch_index * plan.batch_size
    stop = min(start + plan.batch_size, len(plan.indices))
    indices = plan.indices[start:stop]
    pixels = data.images[indices].copy()
    if plan.augment:
        padded = np.pad(pixels, ((0, 0), (0, 0), (4, 4), (4, 4)), mode="constant")
        rows = plan.crop_top[start:stop, None] + np.arange(32)
        columns = plan.crop_left[start:stop, None] + np.arange(32)
        pixels = padded[
            np.arange(len(indices))[:, None, None, None], np.arange(3)[None, :, None, None],
            rows[:, None, :, None], columns[:, None, None, :],
        ]
        flipped = plan.flip[start:stop]
        pixels[flipped] = pixels[flipped, :, :, ::-1]
    cues = plan.cue_ids[start:stop]
    if plan.cue_mode != "none":
        pixels[:, :, :4, :4] = np.asarray(CUE_COLORS, dtype=np.uint8)[cues, :, None, None]
    images = torch.from_numpy(np.ascontiguousarray(pixels)).to(dtype=torch.float32).div_(255.0)
    images.sub_(torch.tensor(MEAN)[None, :, None, None]).div_(torch.tensor(STD)[None, :, None, None])
    return Batch(
        images.to(device), torch.tensor(data.fine_labels[indices], device=device),
        torch.tensor(data.coarse_labels[indices], device=device),
        torch.tensor(indices.copy(), device=device), torch.tensor(cues.copy(), device=device), batch_index,
    )


def get_batch(
    data: CIFAR100Data, plan: EpochPlan, batch_index: int, *, device: str | torch.device = "cpu",
) -> Batch:
    """Replay an intended batch without consuming any RNG or advancing a cursor."""
    _validate_plan_data(data, plan)
    if _nonnegative_int(batch_index, "batch_index") >= plan.num_batches:
        raise IndexError("Batch index is outside this epoch plan")
    return _render_batch(data, plan, batch_index, device)


class BatchIterator(Iterator[Batch]):
    """A synchronous cursor with no hidden prefetch or worker RNG state.

    `next_batch` counts delivered batches. Save its state together with the
    corresponding completed optimizer update, or use get_batch to retry a batch.
    """

    def __init__(
        self, data: CIFAR100Data, plan: EpochPlan, *, next_batch: int = 0,
        device: str | torch.device = "cpu",
    ) -> None:
        _validate_plan_data(data, plan)
        next_batch = _nonnegative_int(next_batch, "next_batch")
        if next_batch > plan.num_batches:
            raise ValueError("Batch cursor exceeds epoch length")
        self.data = data
        self.plan = plan
        self.next_batch = next_batch
        self.device = device

    def __iter__(self) -> BatchIterator:
        return self

    def __next__(self) -> Batch:
        if self.next_batch == self.plan.num_batches:
            raise StopIteration
        batch = _render_batch(self.data, self.plan, self.next_batch, self.device)
        self.next_batch += 1
        return batch

    def state_dict(self) -> dict[str, Any]:
        return {"version": PLAN_VERSION, "plan": self.plan.state_dict(), "next_batch": self.next_batch}

    @classmethod
    def from_state_dict(
        cls, data: CIFAR100Data, state: Mapping[str, Any], *, device: str | torch.device = "cpu",
    ) -> BatchIterator:
        if state.get("version") != PLAN_VERSION:
            raise ValueError("Unsupported batch cursor version")
        return cls(data, EpochPlan.from_state_dict(state["plan"]), next_batch=state["next_batch"], device=device)


def iter_batches(
    data: CIFAR100Data, plan: EpochPlan, *, device: str | torch.device = "cpu", next_batch: int = 0,
) -> BatchIterator:
    return BatchIterator(data, plan, device=device, next_batch=next_batch)


@dataclass(frozen=True)
class SplitArrays:
    """A split-local array view; `indices` retain the original source row IDs."""

    dataset: CIFAR100Data = field(repr=False)
    name: str

    def __len__(self) -> int:
        return len(self.indices)

    @property
    def indices(self) -> np.ndarray:
        return self.dataset.splits[self.name]

    @cached_property
    def images(self) -> np.ndarray:
        result = self.dataset.images[self.indices]
        result.setflags(write=False)
        return result

    @cached_property
    def fine_labels(self) -> np.ndarray:
        return _int_vector(self.dataset.fine_labels[self.indices], "fine_labels")

    @cached_property
    def coarse_labels(self) -> np.ndarray:
        return _int_vector(self.dataset.coarse_labels[self.indices], "coarse_labels")


def _namespace_seed(base: int, training_seed: int) -> int:
    sequence = np.random.SeedSequence([
        _nonnegative_int(base, "RNG namespace"), _nonnegative_int(training_seed, "training_seed"),
    ])
    return int(sequence.generate_state(1, dtype=np.uint64)[0])


class DataStore:
    """Trainer facade. `root` is the project root, with archive in data/raw.

    `config` is the parsed final_candidate_config.json mapping. Preparation is
    train-only and never downloads. Images exposed by train/development/probe
    are NCHW uint8; labels are int64. Training/evaluation batches are normalized
    float32 Torch tensors, with CPU NumPy crop/flip/cue preprocessing.

    Example::

        store = DataStore(project_root, config).prepare()
        plan = store.make_epoch_plan(seed=11, epoch=0)
        stream = store.batches(plan, start_batch=12, device="mps")
        clean = store.make_eval_plan("development", condition="CLEAN")

    Plan hashes exclude method identity. Restoring BatchIterator state preserves
    the complete intended epoch, independent of model depth or RNG consumption.
    """

    def __init__(self, root: str | Path, config: Mapping[str, Any]) -> None:
        self.root = Path(root)
        self.raw_root = self.root / "data" / "raw"
        self.config = json.loads(json.dumps(config))
        self._training_data: CIFAR100Data | None = None
        self._test_data: CIFAR100Data | None = None
        self._validate_config()

    def _validate_config(self) -> None:
        data, cue, rng = self.config["data"], self.config["cue"], self.config["rng"]
        checks = (
            data["source"] == SOURCE_URL, data["archive_md5"] == ARCHIVE_MD5,
            [data["train_per_class"], data["development_per_class"], data["probe_per_class"]] == [425, 50, 25],
            data["normalization"] == {"mean": list(MEAN), "std": list(STD)},
            data["augmentation"] == {"crop_padding": 4, "padding_mode": "constant_zero", "horizontal_flip_p": 0.5},
            cue["patch_size"] == 4, cue["position"] == [0, 0],
            cue["train_correct_probability"] == TRAIN_CORRELATION,
            cue["wrong_mapping"] == "(coarse+1)%20", cue["palette_rgb_uint8"] == [list(rgb) for rgb in CUE_COLORS],
        )
        if not all(checks):
            raise ValueError("Configuration does not match the fixed CIFAR100 data/cue protocol")
        for name in ("split", "probe", "minibatch_base", "augmentation_base", "cue_base", "evaluation_cue"):
            _nonnegative_int(rng[name], name)
        namespaces = [rng[name] for name in ("minibatch_base", "augmentation_base", "cue_base", "evaluation_cue")]
        if len(set(namespaces)) != len(namespaces):
            raise ValueError("Order/augmentation/cue/evaluation namespaces must be distinct")
        if _nonnegative_int(self.config["training"]["batch_size"], "batch_size") == 0:
            raise ValueError("batch_size must be positive")
        if not isinstance(self.config["training"]["drop_last"], bool):
            raise ValueError("drop_last must be a bool")

    def prepare(self) -> DataStore:
        if self._training_data is None:
            self._training_data = load_training_data(
                self.raw_root, split_seed=self.config["rng"]["split"], probe_seed=self.config["rng"]["probe"],
            )
        return self

    def _dataset(self, split: str = "train") -> CIFAR100Data:
        if split == "test":
            if self._test_data is None:
                raise TestSplitLockedError("Call load_test with completion evidence before using test")
            return self._test_data
        if self._training_data is None:
            raise RuntimeError("Call prepare() before using training data")
        return self._training_data

    @property
    def train(self) -> SplitArrays:
        return self._split_view("train")

    @property
    def development(self) -> SplitArrays:
        return self._split_view("dev")

    @property
    def probe(self) -> SplitArrays:
        return self._split_view("probe")

    @property
    def test(self) -> SplitArrays:
        return self._split_view("test")

    def _split_view(self, split: str) -> SplitArrays:
        return SplitArrays(self._dataset(split), split)

    def make_epoch_plan(self, seed: int, epoch: int) -> EpochPlan:
        rng = self.config["rng"]
        return make_epoch_plan(
            self._dataset(), seed=seed, epoch=epoch,
            batch_size=self.config["training"]["batch_size"], drop_last=self.config["training"]["drop_last"],
            order_seed=_namespace_seed(rng["minibatch_base"], seed),
            aug_seed=_namespace_seed(rng["augmentation_base"], seed),
            cue_seed=_namespace_seed(rng["cue_base"], seed),
        )

    def make_eval_plan(
        self, split: str, *, condition: str = "INDEPENDENT", seed: int = 0,
        epoch: int = 0, batch_size: int | None = None,
    ) -> EpochPlan:
        split = "dev" if split == "development" else split
        modes = {"CLEAN": "none", "ALIGNED": "aligned", "INDEPENDENT": "independent", "WRONG": "wrong"}
        if condition not in modes:
            raise ValueError(f"Unknown evaluation condition: {condition}")
        return make_epoch_plan(
            self._dataset(split), split=split, seed=seed, epoch=epoch,
            batch_size=self.config["training"]["batch_size"] if batch_size is None else batch_size,
            cue_mode=modes[condition], augment=False, shuffle=False,
            cue_seed=_namespace_seed(self.config["rng"]["evaluation_cue"], seed),
        )

    def batches(
        self, plan: EpochPlan, *, start_batch: int = 0, device: str | torch.device = "cpu",
    ) -> BatchIterator:
        return iter_batches(self._dataset(plan.split), plan, next_batch=start_batch, device=device)

    def batch(self, plan: EpochPlan, batch_index: int, *, device: str | torch.device = "cpu") -> Batch:
        return get_batch(self._dataset(plan.split), plan, batch_index, device=device)

    def restore_batches(self, state: Mapping[str, Any], *, device: str | torch.device = "cpu") -> BatchIterator:
        return BatchIterator.from_state_dict(self._dataset(state["plan"]["split"]), state, device=device)

    def load_test(
        self, *, all_train_complete: bool = False, completion_evidence: Mapping[str, Any] | None = None,
    ) -> SplitArrays:
        """Require parent-verified COMPLETE records for every seed/method pair.

        Evidence schema: {"completed_runs": [{"seed": 11, "method": "...",
        "status": "COMPLETE"}, ...]}. The parent must obtain these records from
        durable run completion artifacts, after training ALL configured runs.
        """
        if all_train_complete is not True:
            raise TestSplitLockedError("Official test is sealed until all training is complete")
        if not isinstance(completion_evidence, Mapping):
            raise TestSplitLockedError("Parent completion evidence is required")
        records = completion_evidence.get("completed_runs")
        expected = {(seed, method) for seed in self.config["seeds"] for method in self.config["methods"]}
        if not expected or not isinstance(records, list) or len(records) != len(expected):
            raise TestSplitLockedError("Completion evidence must cover every configured seed/method run")
        completed = set()
        for record in records:
            if not isinstance(record, Mapping) or record.get("status") != "COMPLETE":
                raise TestSplitLockedError("Every run must have COMPLETE status")
            seed, method = record.get("seed"), record.get("method")
            if isinstance(seed, bool) or not isinstance(seed, int) or not isinstance(method, str):
                raise TestSplitLockedError("Invalid seed/method in completion evidence")
            pair = (seed, method)
            if pair not in expected or pair in completed:
                raise TestSplitLockedError("Unexpected or duplicated completion record")
            completed.add(pair)
        if completed != expected:
            raise TestSplitLockedError("Not all configured training runs have completed")
        if self._test_data is None:
            self._test_data = _load_test_data(self.raw_root, all_training_complete=True)
        return self.test
