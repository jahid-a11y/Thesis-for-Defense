"""Leakage-safe connected-component grouped stratified dataset splitting (STEP-020)."""

from .grouped_split import (
    SplitRecord,
    SplitSummary,
    UnionFind,
    build_and_verify_split,
    build_metabric_split_records,
    verify_and_write_split0001,
)

__all__ = [
    "SplitRecord",
    "SplitSummary",
    "UnionFind",
    "build_and_verify_split",
    "build_metabric_split_records",
    "verify_and_write_split0001",
]
