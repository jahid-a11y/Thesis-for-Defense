"""Verified REL0001 data loader enforcing manifest hash checks, zero test peeking, and stratified batching."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Sequence

import numpy as np

try:
    import torch
    from torch.utils.data import Sampler
except ImportError:  # pragma: no cover - Phase-1 data-only env fallback
    torch = None  # type: ignore[assignment]
    Sampler = object  # type: ignore[misc, assignment]


@dataclass(frozen=True)
class PartitionData:
    """In-memory multimodal arrays for one REL#### partition."""

    partition: str
    patient_ids: np.ndarray
    numeric: np.ndarray
    missing_flags: np.ndarray
    categorical_ids: np.ndarray
    mrna: np.ndarray
    mrna_mask: np.ndarray
    cna: np.ndarray
    cna_mask: np.ndarray
    t_rfs: np.ndarray
    e_rfs: np.ndarray
    k_competing: np.ndarray

    @property
    def n_samples(self) -> int:
        return int(len(self.patient_ids))

    def to_torch_dict(self, device: str | "torch.device" = "cpu") -> dict[str, "torch.Tensor"]:
        if torch is None:
            raise RuntimeError("PyTorch is required to move PartitionData tensors to device.")
        return {
            "numeric": torch.as_tensor(self.numeric, dtype=torch.float32, device=device),
            "missing_flags": torch.as_tensor(self.missing_flags, dtype=torch.float32, device=device),
            "categorical_ids": torch.as_tensor(self.categorical_ids, dtype=torch.long, device=device),
            "mrna": torch.as_tensor(self.mrna, dtype=torch.float32, device=device),
            "mrna_mask": torch.as_tensor(self.mrna_mask, dtype=torch.float32, device=device),
            "cna": torch.as_tensor(self.cna, dtype=torch.float32, device=device),
            "cna_mask": torch.as_tensor(self.cna_mask, dtype=torch.float32, device=device),
            "t_rfs": torch.as_tensor(self.t_rfs, dtype=torch.float32, device=device),
            "e_rfs": torch.as_tensor(self.e_rfs, dtype=torch.long, device=device),
            "k_competing": torch.as_tensor(self.k_competing, dtype=torch.long, device=device),
        }


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def load_rel0001_partitions(
    release_dir: Path,
    partitions: Sequence[str] = ("train", "val"),
    *,
    expected_manifest_sha256: str | None = None,
    allow_test: bool = False,
    g11_freeze_record: str | None = None,
) -> tuple[dict[str, PartitionData], dict]:
    """Load verified REL#### partitions, blocking sealed 'test' reads before G11 freeze."""
    req = [p.strip().lower() for p in partitions]
    if "test" in req and (not allow_test or not g11_freeze_record):
        raise PermissionError(
            "Sealed 'test' partition cannot be loaded before STEP-031 (G11) freeze with explicit allow_test=True and g11_freeze_record."
        )

    manifest_path = release_dir / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Release manifest missing: {manifest_path}")
    if expected_manifest_sha256 is not None:
        actual = _sha256_file(manifest_path)
        if actual != expected_manifest_sha256.upper():
            raise ValueError(f"Release manifest SHA-256 mismatch: {actual} != {expected_manifest_sha256}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    out: dict[str, PartitionData] = {}
    for part in req:
        c_path = release_dir / f"{part}_clinical.npz"
        o_path = release_dir / f"{part}_omics.npz"
        for fpath in (c_path, o_path):
            if fpath.name in manifest.get("files_sha256", {}):
                actual_f = _sha256_file(fpath)
                if actual_f != manifest["files_sha256"][fpath.name]:
                    raise ValueError(f"Corrupt or modified archive {fpath.name}: {actual_f}")

        with np.load(c_path, allow_pickle=False) as c_npz, np.load(o_path, allow_pickle=False) as o_npz:
            if not np.array_equal(c_npz["patient_ids"], o_npz["patient_ids"]):
                raise ValueError(f"Patient ID alignment mismatch between clinical and omics in '{part}'.")
            out[part] = PartitionData(
                partition=part,
                patient_ids=c_npz["patient_ids"].copy(),
                numeric=c_npz["numeric_matrix"].astype(np.float32, copy=True),
                missing_flags=c_npz["missing_flags"].astype(np.float32, copy=True),
                categorical_ids=c_npz["categorical_ids"].astype(np.int64, copy=True),
                mrna=o_npz["mrna_matrix"].astype(np.float32, copy=True),
                mrna_mask=o_npz["mrna_block_mask"].astype(np.float32, copy=True),
                cna=o_npz["cna_matrix"].astype(np.float32, copy=True),
                cna_mask=o_npz["cna_block_mask"].astype(np.float32, copy=True),
                t_rfs=c_npz["t_rfs_months"].astype(np.float32, copy=True),
                e_rfs=c_npz["e_rfs"].astype(np.int64, copy=True),
                k_competing=c_npz["k_competing"].astype(np.int64, copy=True),
            )
    return out, manifest


def make_classical_feature_matrix(
    data: PartitionData,
    *,
    mode: str = "multimodal",
    include_omics: bool = True,
) -> np.ndarray:
    """Assemble clean float32 feature matrix for Tier 1-2 classical survival/IPCW comparators."""
    clin_part = np.hstack([data.numeric[:, :5], data.missing_flags[:, :5], data.categorical_ids[:, :7].astype(np.float32)])
    if mode == "clinical":
        return clin_part.astype(np.float32)

    struct_mol = np.hstack([data.numeric[:, 5:6], data.missing_flags[:, 5:6], data.categorical_ids[:, 7:].astype(np.float32)])
    blocks = [clin_part, struct_mol] if mode == "multimodal" else [struct_mol]
    if include_omics:
        blocks.extend([data.mrna, data.mrna_mask[:, None], data.cna, data.cna_mask[:, None]])
    return np.hstack(blocks).astype(np.float32)


class EventStratifiedBatchSampler(Sampler):  # type: ignore[misc]
    """Minibatch sampler guaranteeing proportional E=1 events in every survival batch (OS §5.2)."""

    def __init__(
        self,
        events: np.ndarray,
        batch_size: int = 256,
        *,
        seed: int = 42,
        min_events_per_batch: int = 2,
    ) -> None:
        self.events = np.asarray(events, dtype=np.int64)
        self.batch_size = int(batch_size)
        self.seed = int(seed)
        self.epoch = 0
        self.min_events_per_batch = int(min_events_per_batch)
        self.event_idx = np.where(self.events > 0)[0]
        self.cens_idx = np.where(self.events == 0)[0]
        if len(self.event_idx) < self.min_events_per_batch:
            raise ValueError(
                f"Cannot build event-stratified batches: total events={len(self.event_idx)} < min_events_per_batch={self.min_events_per_batch}."
            )

    def __len__(self) -> int:
        return max(1, int(np.ceil(len(self.events) / self.batch_size)))

    def __iter__(self) -> Iterator[list[int]]:
        rng = np.random.default_rng(self.seed + self.epoch)
        self.epoch += 1
        ev = rng.permutation(self.event_idx)
        ce = rng.permutation(self.cens_idx)
        n_batches = len(self)
        ev_splits = np.array_split(ev, n_batches)
        ce_splits = np.array_split(ce, n_batches)
        for eb, cb in zip(ev_splits, ce_splits):
            if len(eb) < self.min_events_per_batch:
                raise RuntimeError(
                    f"Event-stratified batch violation: batch contains {len(eb)} events < {self.min_events_per_batch}."
                )
            combined = np.concatenate([eb, cb])
            rng.shuffle(combined)
            yield [int(i) for i in combined]
