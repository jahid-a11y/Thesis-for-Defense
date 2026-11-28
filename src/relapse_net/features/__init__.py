"""Feature ontology, modality separation, and target/outcome leakage firewall."""

from .endpoint_builder import (
    EndpointCohortResult,
    PatientEndpointRecord,
    build_metabric_endpoints,
    build_scanb_os_endpoints,
    build_tcga_endpoints,
    horizon_binary_status,
)
from .leakage_firewall import (
    LeakageViolationError,
    ModalityBoundaryError,
    assert_no_leakage,
    assert_valid_predictor_partition,
    load_firewall_rules,
    normalize_feature_name,
)

__all__ = [
    "EndpointCohortResult",
    "LeakageViolationError",
    "ModalityBoundaryError",
    "PatientEndpointRecord",
    "assert_no_leakage",
    "assert_valid_predictor_partition",
    "build_metabric_endpoints",
    "build_scanb_os_endpoints",
    "build_tcga_endpoints",
    "horizon_binary_status",
    "load_firewall_rules",
    "normalize_feature_name",
]
