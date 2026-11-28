"""Zero-leakage classical tabular & SVD omics feature builders fitted strictly on Train (STEP-028)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_selection import VarianceThreshold
from sklearn.preprocessing import StandardScaler

from src.relapse_net.data.release_loader import PartitionData


def _one_hot_cats(cat_ids: np.ndarray, vocab_sizes: Sequence[int]) -> np.ndarray:
    """Deterministic fixed-width one-hot encoding dropping index 0 only if empty via Train VarianceThreshold."""
    cols: list[np.ndarray] = []
    n = cat_ids.shape[0]
    for j, v in enumerate(vocab_sizes):
        oh = np.zeros((n, int(v)), dtype=np.float32)
        idx = np.clip(cat_ids[:, j], 0, int(v) - 1)
        oh[np.arange(n), idx] = 1.0
        cols.append(oh)
    return np.hstack(cols) if cols else np.empty((n, 0), dtype=np.float32)


@dataclass(frozen=True)
class TabularTransformState:
    """Train-fitted tabular transforms reusable cleanly on Val/Test without peeking."""

    clin_vt: VarianceThreshold
    full_scaler: StandardScaler | None
    rna_svd: TruncatedSVD | None
    cna_svd: TruncatedSVD | None
    omics_svd_k: int

    def transform_clinical(self, part: PartitionData, manifest: Mapping[str, Any]) -> np.ndarray:
        schema = manifest["schema"]
        cat_names = schema["categorical_feature_names"]
        vocab_map = schema["categorical_vocab_sizes"]
        n_clin_num = int(schema.get("n_clin_num", 5))
        n_clin_cat = int(schema.get("n_clin_cat", 7))
        clin_vocabs = [int(vocab_map[c]) for c in cat_names[:n_clin_cat]]
        raw = np.hstack([
            part.numeric[:, :n_clin_num],
            part.missing_flags[:, :n_clin_num],
            _one_hot_cats(part.categorical_ids[:, :n_clin_cat], clin_vocabs),
        ])
        return self.clin_vt.transform(raw).astype(np.float32)

    def transform_multimodal(self, part: PartitionData, manifest: Mapping[str, Any]) -> np.ndarray:
        schema = manifest["schema"]
        cat_names = schema["categorical_feature_names"]
        vocab_map = schema["categorical_vocab_sizes"]
        n_clin_num = int(schema.get("n_clin_num", 5))
        n_clin_cat = int(schema.get("n_clin_cat", 7))
        mol_vocabs = [int(vocab_map[c]) for c in cat_names[n_clin_cat:]]
        clin_part = self.transform_clinical(part, manifest)
        struct_mol = np.hstack([
            part.numeric[:, n_clin_num:],
            part.missing_flags[:, n_clin_num:],
            _one_hot_cats(part.categorical_ids[:, n_clin_cat:], mol_vocabs),
        ])

        if self.omics_svd_k > 0 and self.rna_svd is not None and self.cna_svd is not None:
            rna_feat = self.rna_svd.transform(part.mrna).astype(np.float32)
            cna_feat = self.cna_svd.transform(part.cna).astype(np.float32)
        else:
            rna_feat = part.mrna.astype(np.float32)
            cna_feat = part.cna.astype(np.float32)

        raw_mm = np.hstack([clin_part, struct_mol, rna_feat, part.mrna_mask[:, None], cna_feat, part.cna_mask[:, None]])
        if self.full_scaler is not None:
            return self.full_scaler.transform(raw_mm).astype(np.float32)
        return raw_mm.astype(np.float32)


def fit_tabular_transforms(
    tr: PartitionData,
    manifest: Mapping[str, Any],
    *,
    omics_svd_k: int = 0,
    scale_multimodal: bool = True,
    seed: int = 42,
) -> TabularTransformState:
    """Fit VarianceThreshold, TruncatedSVD, and StandardScaler strictly on Train partition."""
    if tr.partition.strip().lower() != "train":
        raise PermissionError(f"Tabular feature transforms must be fitted strictly on 'train' (got {tr.partition!r}).")

    schema = manifest["schema"]
    cat_names = schema["categorical_feature_names"]
    vocab_map = schema["categorical_vocab_sizes"]
    n_clin_num = int(schema.get("n_clin_num", 5))
    n_clin_cat = int(schema.get("n_clin_cat", 7))
    clin_vocabs = [int(vocab_map[c]) for c in cat_names[:n_clin_cat]]
    mol_vocabs = [int(vocab_map[c]) for c in cat_names[n_clin_cat:]]

    raw_clin = np.hstack([
        tr.numeric[:, :n_clin_num],
        tr.missing_flags[:, :n_clin_num],
        _one_hot_cats(tr.categorical_ids[:, :n_clin_cat], clin_vocabs),
    ])
    clin_vt = VarianceThreshold(threshold=0.0).fit(raw_clin)
    clin_tr = clin_vt.transform(raw_clin)

    rna_svd = None
    cna_svd = None
    eff_k = int(omics_svd_k)
    if eff_k > 0:
        max_k_rna = max(1, min(eff_k, tr.mrna.shape[0] - 1, tr.mrna.shape[1] - 1))
        max_k_cna = max(1, min(eff_k, tr.cna.shape[0] - 1, tr.cna.shape[1] - 1))
        rna_svd = TruncatedSVD(n_components=max_k_rna, random_state=seed).fit(tr.mrna)
        cna_svd = TruncatedSVD(n_components=max_k_cna, random_state=seed).fit(tr.cna)
        rna_feat = rna_svd.transform(tr.mrna)
        cna_feat = cna_svd.transform(tr.cna)
    else:
        rna_feat = tr.mrna
        cna_feat = tr.cna

    full_scaler = None
    if scale_multimodal:
        struct_mol = np.hstack([
            tr.numeric[:, n_clin_num:],
            tr.missing_flags[:, n_clin_num:],
            _one_hot_cats(tr.categorical_ids[:, n_clin_cat:], mol_vocabs),
        ])
        raw_mm = np.hstack([clin_tr, struct_mol, rna_feat, tr.mrna_mask[:, None], cna_feat, tr.cna_mask[:, None]])
        full_scaler = StandardScaler().fit(raw_mm)

    return TabularTransformState(
        clin_vt=clin_vt,
        full_scaler=full_scaler,
        rna_svd=rna_svd,
        cna_svd=cna_svd,
        omics_svd_k=eff_k,
    )
