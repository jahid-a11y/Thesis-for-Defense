"""Leakage-guarded REL0001 dataset loader & event-stratified sampler (STEP-025)."""

from .release_loader import (
    EventStratifiedBatchSampler,
    PartitionData,
    load_rel0001_partitions,
    make_classical_feature_matrix,
)

__all__ = [
    "EventStratifiedBatchSampler",
    "PartitionData",
    "load_rel0001_partitions",
    "make_classical_feature_matrix",
]
