"""Synthetic-only audits. Never download or open the official test split.

Run from Desktop with the existing Torch/NumPy interpreter::

    PYTHONPATH=src python -B -m unittest discover -s tests -p test_data.py
"""

from __future__ import annotations

import builtins
import hashlib
import io
import json
import pickle
import random
import sys
import tarfile
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import data as d


def synthetic_data(count: int = 97, *, coarse_label: int | None = None) -> d.CIFAR100Data:
    pixels = (np.arange(count * 3072, dtype=np.uint32) % 251).astype(np.uint8).reshape(count, 3, 32, 32)
    fine = np.arange(count) % 100
    coarse = fine // 5 if coarse_label is None else np.full(count, coarse_label)
    dev_start, probe_start = count * 3 // 4, count * 7 // 8
    return d.CIFAR100Data(pixels, fine, coarse, {
        "train": np.arange(dev_start), "dev": np.arange(dev_start, probe_start),
        "probe": np.arange(probe_start, count),
    })


def md5_bytes(value: bytes) -> str:
    return hashlib.md5(value, usedforsecurity=False).hexdigest()


class SplitAudit(unittest.TestCase):
    def test_exact_stratification_disjoint_cover_and_reproducibility(self):
        labels = np.random.default_rng(77).permutation(np.repeat(np.arange(100), 500))
        first = d.stratified_split(labels, seed=19)
        again = d.stratified_split(labels, seed=19)
        different = d.stratified_split(labels, seed=20)
        for name, expected in (("train", 425), ("dev", 50), ("probe", 25)):
            self.assertEqual(len(first[name]), expected * 100)
            np.testing.assert_array_equal(np.bincount(labels[first[name]], minlength=100), expected)
            np.testing.assert_array_equal(first[name], again[name])
            self.assertFalse(np.array_equal(first[name], different[name]))
        all_indices = np.concatenate(list(first.values()))
        np.testing.assert_array_equal(np.sort(all_indices), np.arange(50000))

    def test_split_rejects_incorrect_count_labels_and_distribution(self):
        labels = np.repeat(np.arange(100), 500)
        invalid = labels.copy()
        invalid[0] = 1
        for sample in (labels[:-1], labels.astype(float), invalid, labels + 1):
            with self.subTest(shape=sample.shape, dtype=sample.dtype), self.assertRaises(ValueError):
                d.stratified_split(sample)

    def test_data_rejects_overlap_and_cross_source_splits(self):
        data = synthetic_data()
        bad = dict(data.splits)
        bad["dev"] = data.splits["train"][:len(data.splits["dev"])]
        with self.assertRaises(ValueError):
            replace(data, splits=bad)
        with self.assertRaises(ValueError):
            replace(data, source="test")


class SourceIsolationAudit(unittest.TestCase):
    def test_prepare_missing_source_never_downloads_implicitly(self):
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(d.urllib.request, "urlopen") as network:
            with self.assertRaises(FileNotFoundError):
                d.prepare_cifar100(Path(directory) / "absent")
            network.assert_not_called()
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_training_load_opens_only_train_meta_and_checks_md5(self):
        # This is a locally generated train-format fixture, not dataset content.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / d.BASE_FOLDER
            folder.mkdir()
            fine = np.repeat(np.arange(100), 500)
            payload = {
                "data": np.zeros((50000, 3072), dtype=np.uint8),
                "fine_labels": fine.tolist(), "coarse_labels": (fine // 5).tolist(),
            }
            with (folder / "train").open("wb") as handle:
                pickle.dump(payload, handle, protocol=4)
            del payload
            (folder / "meta").write_bytes(b"synthetic metadata, no test fixture")
            train_md5, meta_md5 = d._md5(folder / "train"), d._md5(folder / "meta")
            opened = []
            path_open, builtin_open = Path.open, builtins.open

            def guarded_path_open(path, *args, **kwargs):
                self.assertIn(path.name, ("train", "meta"), f"Unexpected source read: {path}")
                opened.append(path.name)
                return path_open(path, *args, **kwargs)

            def guarded_builtin_open(path, *args, **kwargs):
                self.assertNotEqual(Path(path).name, "test", "Test split was opened")
                return builtin_open(path, *args, **kwargs)

            with mock.patch.object(d, "TRAIN_MD5", train_md5), mock.patch.object(d, "META_MD5", meta_md5), \
                 mock.patch.object(Path, "open", guarded_path_open), \
                 mock.patch.object(builtins, "open", guarded_builtin_open), \
                 mock.patch.object(d.urllib.request, "urlopen") as network:
                loaded = d.load_training_data(root, split_seed=43)
            self.assertEqual(set(opened), {"train", "meta"})
            self.assertEqual(loaded.images.shape, (50000, 3, 32, 32))
            self.assertFalse(loaded.provenance["test_opened"])
            self.assertEqual(set(loaded.splits), {"train", "dev", "probe"})
            self.assertEqual(loaded.provenance["split_seed"], 43)
            network.assert_not_called()
            for name, count in d.SPLIT_COUNTS.items():
                np.testing.assert_array_equal(np.bincount(loaded.fine_labels[loaded.splits[name]]), count)

    def test_bad_train_checksum_fails_before_pickle(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "train"
            path.write_bytes(b"invalid synthetic data")
            with mock.patch.object(d.pickle, "load") as decode, self.assertRaises(d.IntegrityError):
                d._load_source(path, d.TRAIN_MD5, 500)
            decode.assert_not_called()

    def test_test_gate_precedes_all_filesystem_access(self):
        with mock.patch.object(d, "Path", side_effect=AssertionError("Filesystem consulted")):
            for flag in (False, None, 0, 1, "true"):
                with self.subTest(flag=flag), self.assertRaises(d.TestSplitLockedError):
                    d._load_test_data("unused", all_training_complete=flag)

    def _archive(self, root: Path, *, symlink_train=False, duplicate_train=False):
        content = {"train": b"synthetic training payload", "meta": b"synthetic metadata"}
        with tarfile.open(root / d.ARCHIVE_NAME, "w:gz") as archive:
            for name, value in content.items():
                header = tarfile.TarInfo(f"{d.BASE_FOLDER}/{name}")
                header.size = len(value)
                if name == "train" and symlink_train:
                    header.type = tarfile.SYMTYPE
                    header.linkname = "../test"
                    header.size = 0
                    archive.addfile(header)
                else:
                    archive.addfile(header, io.BytesIO(value))
                if name == "train" and duplicate_train:
                    archive.addfile(header, io.BytesIO(value))
            # Only a sentinel, never real test images/labels. It must stay unopened.
            sentinel = b"SEALED"
            header = tarfile.TarInfo(f"{d.BASE_FOLDER}/test")
            header.size = len(sentinel)
            archive.addfile(header, io.BytesIO(sentinel))
        return content

    def test_prepare_archive_extracts_only_train_meta(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            content = self._archive(root)
            extracted = []
            original = tarfile.TarFile.extractfile

            def guard(archive, member):
                name = member.name if isinstance(member, tarfile.TarInfo) else member
                self.assertNotEqual(name, f"{d.BASE_FOLDER}/test")
                extracted.append(name)
                return original(archive, member)

            with mock.patch.object(d, "ARCHIVE_MD5", d._md5(root / d.ARCHIVE_NAME)), \
                 mock.patch.object(d, "TRAIN_MD5", md5_bytes(content["train"])), \
                 mock.patch.object(d, "META_MD5", md5_bytes(content["meta"])), \
                 mock.patch.object(tarfile.TarFile, "extractfile", guard), \
                 mock.patch.object(d.urllib.request, "urlopen") as network:
                prepared = d.prepare_cifar100(root)
                d.prepare_cifar100(root)
            self.assertEqual(extracted, [f"{d.BASE_FOLDER}/train", f"{d.BASE_FOLDER}/meta"])
            self.assertEqual({path.name for path in (root / d.BASE_FOLDER).iterdir()}, {"train", "meta"})
            self.assertFalse(prepared["test_opened"])
            network.assert_not_called()

    def test_archive_checksum_is_checked_before_opening_members(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._archive(root)
            with mock.patch.object(d.tarfile, "open") as archive, self.assertRaises(d.IntegrityError):
                d.prepare_cifar100(root)
            archive.assert_not_called()

    def test_rejects_symlink_and_duplicate_train_members(self):
        for option in ("symlink_train", "duplicate_train"):
            with self.subTest(option=option), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self._archive(root, **{option: True})
                with mock.patch.object(d, "ARCHIVE_MD5", d._md5(root / d.ARCHIVE_NAME)), self.assertRaises(d.IntegrityError):
                    d.prepare_cifar100(root)


class PlanAndBatchAudit(unittest.TestCase):
    def setUp(self):
        self.data = synthetic_data()

    def test_streams_are_independent_and_do_not_touch_global_rng(self):
        py_state = random.getstate()
        np_state = np.random.get_state()
        torch_state = torch.get_rng_state().clone()
        base = d.make_epoch_plan(self.data, seed=37)
        no_aug = d.make_epoch_plan(self.data, seed=37, augment=False)
        no_cue = d.make_epoch_plan(self.data, seed=37, cue_mode="none")
        changed_aug = d.make_epoch_plan(self.data, seed=37, aug_seed=99)
        changed_cue = d.make_epoch_plan(self.data, seed=37, cue_seed=99)
        changed_order = d.make_epoch_plan(self.data, seed=37, order_seed=99)
        for plan in (no_aug, no_cue, changed_aug, changed_cue):
            np.testing.assert_array_equal(base.indices, plan.indices)
        for plan in (no_aug, changed_aug):
            np.testing.assert_array_equal(base.cue_ids, plan.cue_ids)
        for plan in (no_cue, changed_cue, changed_order):
            np.testing.assert_array_equal(base.crop_top, plan.crop_top)
            np.testing.assert_array_equal(base.crop_left, plan.crop_left)
            np.testing.assert_array_equal(base.flip, plan.flip)
        self.assertFalse(np.array_equal(base.crop_top, changed_aug.crop_top))
        self.assertFalse(np.array_equal(base.cue_ids, changed_cue.cue_ids))
        self.assertFalse(np.array_equal(base.indices, changed_order.indices))
        d.get_batch(self.data, base, 0)
        self.assertEqual(random.getstate(), py_state)
        np.testing.assert_array_equal(np.random.get_state()[1], np_state[1])
        self.assertEqual(np.random.get_state()[2:], np_state[2:])
        self.assertTrue(torch.equal(torch.get_rng_state(), torch_state))

    def test_replay_is_exact_after_partial_epoch_and_global_rng_noise(self):
        plan = d.make_epoch_plan(self.data, seed=731, epoch=4, batch_size=11)
        stream = d.iter_batches(self.data, plan)
        next(stream)
        next(stream)
        state = json.loads(json.dumps(stream.state_dict()))
        expected = list(stream)
        np.random.default_rng(84).random(1000)
        with torch.random.fork_rng():
            torch.rand(1000)
            resumed = d.BatchIterator.from_state_dict(self.data, state)
            actual = list(resumed)
        self.assertEqual(len(actual), len(expected))
        for before, after in zip(expected, actual):
            self.assertEqual(before.batch_index, after.batch_index)
            for name in ("images", "fine_labels", "coarse_labels", "indices", "cue_ids"):
                self.assertTrue(torch.equal(getattr(before, name), getattr(after, name)), name)
        self.assertEqual(list(d.BatchIterator.from_state_dict(self.data, resumed.state_dict())), [])
        self.assertEqual(plan.state_dict(), d.make_epoch_plan(self.data, seed=731, epoch=4, batch_size=11).state_dict())
        self.assertNotEqual(plan.state_dict(), d.make_epoch_plan(self.data, seed=731, epoch=5, batch_size=11).state_dict())

    def test_checkpoint_is_detached_and_corruption_is_rejected(self):
        plan = d.make_epoch_plan(self.data)
        state = plan.state_dict()
        state["indices"][0] = -7
        self.assertGreaterEqual(plan.indices[0], 0)
        with self.assertRaisesRegex(ValueError, "checksum"):
            d.EpochPlan.from_state_dict(state)
        stream = d.iter_batches(self.data, plan)
        state = stream.state_dict()
        state["next_batch"] = plan.num_batches + 1
        with self.assertRaises(ValueError):
            d.BatchIterator.from_state_dict(self.data, state)

    def test_plan_cannot_cross_split_or_data_boundaries(self):
        plan = d.make_epoch_plan(self.data, split="dev")
        bad = replace(plan, indices=np.arange(len(plan.indices)))
        with self.assertRaisesRegex(ValueError, "own split"):
            d.iter_batches(self.data, bad)
        changed = self.data.images.copy()
        changed[0, 0, 0, 0] ^= 1
        with self.assertRaisesRegex(ValueError, "different data"):
            d.iter_batches(replace(self.data, images=changed), plan)
        with self.assertRaises(ValueError):
            d.make_epoch_plan(self.data, split="test")
        with self.assertRaises(ValueError):
            d.make_epoch_plan(self.data, split="dev", augment=True)

    def test_every_example_once_and_tail_batches(self):
        for drop_last in (False, True):
            with self.subTest(drop_last=drop_last):
                plan = d.make_epoch_plan(self.data, batch_size=11, drop_last=drop_last)
                batches = list(d.iter_batches(self.data, plan))
                indices = torch.cat([batch.indices for batch in batches]).numpy()
                expected_count = len(plan.indices) // 11 * 11 if drop_last else len(plan.indices)
                self.assertEqual(len(batches), plan.num_batches)
                np.testing.assert_array_equal(indices, plan.indices[:expected_count])
                self.assertEqual(len(np.unique(indices)), expected_count)
                self.assertEqual(batches[-1].images.shape[0], 11 if drop_last else len(plan.indices) % 11)
                for i, batch in enumerate(batches):
                    self.assertTrue(torch.equal(batch.images, d.get_batch(self.data, plan, i).images))
        tiny = d.make_epoch_plan(self.data, batch_size=1000, drop_last=True)
        self.assertEqual(list(d.iter_batches(self.data, tiny)), [])

    def test_batch_size_does_not_change_intended_transforms(self):
        small = d.make_epoch_plan(self.data, seed=51, batch_size=7)
        large = d.make_epoch_plan(self.data, seed=51, batch_size=31)
        x_small = torch.cat([batch.images for batch in d.iter_batches(self.data, small)])
        x_large = torch.cat([batch.images for batch in d.iter_batches(self.data, large)])
        self.assertTrue(torch.equal(x_small, x_large))

    def test_crop_flip_then_top_left_cue_then_normalize(self):
        plan = d.make_epoch_plan(self.data, seed=86, batch_size=72, cue_mode="wrong")
        original = self.data.images.copy()
        batch = d.get_batch(self.data, plan, 0)
        palette = np.asarray(d.CUE_COLORS, dtype=np.uint8)
        mean = torch.tensor(d.MEAN)[:, None, None]
        std = torch.tensor(d.STD)[:, None, None]
        self.assertTrue(plan.flip.any())
        self.assertTrue((plan.crop_top != 4).any())
        for position, index in enumerate(plan.indices):
            padded = np.pad(original[index], ((0, 0), (4, 4), (4, 4)))
            top, left = plan.crop_top[position], plan.crop_left[position]
            expected = padded[:, top:top + 32, left:left + 32].copy()
            if plan.flip[position]:
                expected = expected[:, :, ::-1].copy()
            expected[:, :4, :4] = palette[plan.cue_ids[position], :, None, None]
            expected = (torch.tensor(expected, dtype=torch.float32) / 255 - mean) / std
            self.assertTrue(torch.equal(batch.images[position], expected), f"sample {position}")
        np.testing.assert_array_equal(original, self.data.images)
        self.assertEqual(len(set(d.CUE_COLORS)), 20)

    def test_eval_defaults_uniform_uncropped_and_wrong_wraps(self):
        data = synthetic_data(coarse_label=19)
        for split in ("dev", "probe"):
            plan = d.make_epoch_plan(data, split=split, seed=9)
            self.assertFalse(plan.augment)
            self.assertFalse(plan.shuffle)
            self.assertEqual(plan.cue_mode, "independent")
            np.testing.assert_array_equal(plan.indices, data.splits[split])
            wrong = d.make_epoch_plan(data, split=split, cue_mode="wrong")
            np.testing.assert_array_equal(wrong.cue_ids, 0)
            clean = d.make_epoch_plan(data, split=split, cue_mode="none")
            batch = d.get_batch(data, clean, 0)
            expected = torch.tensor(data.images[clean.indices], dtype=torch.float32) / 255
            expected = (expected - torch.tensor(d.MEAN)[None, :, None, None]) / torch.tensor(d.STD)[None, :, None, None]
            self.assertTrue(torch.equal(batch.images, expected))

    def test_correlation_and_uniform_incorrect_distribution(self):
        # Repeated synthetic epochs give >100k draws without loading real data.
        data = synthetic_data(count=2000, coarse_label=7)
        cues = np.concatenate([d.make_epoch_plan(data, seed=19, epoch=e).cue_ids for e in range(80)])
        self.assertLess(abs(np.mean(cues == 7) - 0.9), 0.004)
        incorrect = cues[cues != 7]
        counts = np.bincount(incorrect, minlength=20)
        self.assertEqual(counts[7], 0)
        expected = len(incorrect) / 19
        self.assertLess(np.max(np.abs(np.delete(counts, 7) - expected)), expected * 0.16)

    def test_eval_uniform_includes_correct_and_is_label_independent(self):
        data = synthetic_data(count=2000, coarse_label=7)
        other_labels = replace(data, coarse_labels=np.full(len(data.images), 16))
        uniform = []
        for epoch in range(160):
            plan = d.make_epoch_plan(data, split="dev", epoch=epoch, seed=31)
            changed = d.make_epoch_plan(other_labels, split="dev", epoch=epoch, seed=31)
            np.testing.assert_array_equal(plan.cue_ids, changed.cue_ids)
            uniform.append(plan.cue_ids)
        counts = np.bincount(np.concatenate(uniform), minlength=20)
        expected = sum(counts) / 20
        self.assertLess(np.max(np.abs(counts - expected)), expected * 0.10)
        self.assertGreater(counts[7], 0)
        dev = d.make_epoch_plan(data, split="dev", seed=31)
        probe = d.make_epoch_plan(data, split="probe", seed=31)
        self.assertFalse(np.array_equal(dev.cue_ids, probe.cue_ids))


if __name__ == "__main__":
    unittest.main()
