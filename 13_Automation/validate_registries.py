#!/usr/bin/env python3
"""Validate canonical Appendix B registries, IDs, gates, and folder contracts."""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GOVERNANCE_COLS = ["Owner", "Version", "Status", "Created", "Updated", "EvidencePath"]

REGISTRY_SCHEMAS: dict[str, tuple[str, list[str]]] = {
    "01_Project_Management/decisions.csv": (
        "DecisionID",
        ["UD", "Question", "Decision", "Approver", "ApprovalDate", "BlocksStep", "OptionsEvidence", "Supersedes", "AffectedGates"],
    ),
    "01_Project_Management/risk_register.csv": (
        "RiskID",
        ["Description", "Trigger", "Probability", "Impact", "Mitigation", "Contingency", "ReviewDate"],
    ),
    "01_Project_Management/gates.csv": (
        "AssessmentID",
        ["GateID", "EntityVersions", "Outcome", "CriteriaReport", "Assessor", "Approval", "AssessmentDate", "Supersedes", "Invalidates"],
    ),
    "02_Literature/papers.csv": (
        "PaperID",
        ["ReportRef", "Title", "Authors", "Year", "Venue", "DOI", "SourceURL", "Access", "FullTextPath", "MetadataVerified", "ReadingStatus", "Cohort", "SampleSize", "Modalities", "SurvivalLoss", "XAI", "Limitations", "CitationKey"],
    ),
    "02_Literature/citation_audit.csv": (
        "CitationAuditID",
        ["ReportRef", "ReportCitationText", "VerifiedDOI", "VerifiedAuthorsTitleVenueYear", "DiscrepancyType", "ResolutionPaperID"],
    ),
    "02_Literature/screening.csv": (
        "ScreeningID",
        ["PaperID", "SearchRecord", "Stage", "Decision", "Reason", "Reviewer", "ConflictResolution", "DuplicateOf"],
    ),
    "02_Literature/gaps.csv": (
        "GapID",
        ["SourceGapRef", "Statement", "SupportingPapers", "ContradictingPapers", "SearchCoverage", "Feasibility", "ApprovedRQ", "DecisionRecord"],
    ),
    "02_Literature/claims.csv": (
        "ClaimID",
        ["Statement", "Scope", "PaperIDs", "SourceLocators", "ExperimentIDs", "EvaluationIDs", "AssetIDs", "Contradictions", "Uncertainty", "Verification", "WritingIDs"],
    ),
    "03_Datasets/candidates.csv": (
        "CandidateID",
        ["Name", "SourceURL", "PatientCountReported", "FeatureCountReported", "ModalitiesAvailable", "Access", "LicenseEvidence", "GroupingKeys", "ProvenanceStatus", "DuplicateOf", "SelectionDecision"],
    ),
    "03_Datasets/datasets.csv": (
        "DatasetID",
        ["CandidateID", "SourceVersion", "Provenance", "PermissionRecord", "EthicsRecord", "LicenseRecord", "ManifestHash", "RawRowCount", "UniquePatientCount", "DuplicateCount", "CardPath", "RestrictedLocation"],
    ),
    "04_Features_Endpoints/features.csv": (
        "FeatureID",
        ["ColumnName", "Modality", "DataType", "Unit", "ValidRange", "MissingRateTrain", "LeakageStatus", "TreatmentConfoundingFlag", "TransformRule", "ClinicalApprover", "FeatureReleaseID"],
    ),
    "04_Features_Endpoints/feature_releases.csv": (
        "FeatureReleaseID",
        ["DatasetID", "EndpointFormula", "HorizonsMonths", "CompetingRiskMode", "PredictorCountClinical", "PredictorCountMolecular", "LeakageBlacklistHash", "FeatureMapHash", "QAReportPath"],
    ),
    "03_Datasets/releases.csv": (
        "ReleaseID",
        ["DatasetID", "FeatureReleaseID", "SplitID", "PreprocessingID", "ManifestHash", "TrainCount", "ValCount", "TestCount", "EventCount", "RestrictedLocation", "ParentRelease", "ChangeReason"],
    ),
    "05_Preprocessing/preprocessing_registry.csv": (
        "PreprocessingID",
        ["InputManifest", "Operations", "ConfigPath", "ConfigHash", "FitPartition", "FitStateHash", "SchemaContract", "CodeRevision", "ValidationReport", "OutputManifest"],
    ),
    "06_Models/candidates.csv": (
        "CandidateID",
        ["Tier", "Implementation", "Framework", "Version", "FusionType", "SurvivalLoss", "XAIHook", "Compatibility", "Limitations", "SelectionDecision"],
    ),
    "06_Models/model_registry.csv": (
        "ModelID",
        ["CandidateID", "ExperimentID", "RunID", "CheckpointID", "ReleaseID", "FeatureMapHash", "PreprocessingID", "BreslowOrGridHash", "ArtifactLocation", "CardPath", "EvaluationIDs", "IntendedUse"],
    ),
    "07_Experiments/experiment_registry.csv": (
        "ExperimentID",
        ["RQ", "ComparisonFactor", "ParentComparison", "ReleaseID", "ModelCandidate", "ConfigPath", "ConfigHash", "SourceCommit", "Seed", "RunIDs", "Start", "End", "StoppingReason", "ValEvaluationIDs", "FailureReport", "Conclusion"],
    ),
    "08_Checkpoints/checkpoint_registry.csv": (
        "CheckpointID",
        ["ExperimentID", "RunID", "EpochStep", "Role", "StateComponents", "ConfigHash", "ModelHash", "ArtifactPath", "SHA256", "Bytes", "BackupPath", "RestoreEvidence"],
    ),
    "09_Evaluation/evaluation_registry.csv": (
        "EvaluationID",
        ["ExperimentID", "ModelID", "CheckpointID", "ReleaseID", "Partition", "ProtocolHash", "PredictionHash", "MetricPath", "CalibrationPath", "StatPath", "XAIPath", "FreezeRecord", "ReportPath", "Deviations"],
    ),
    "10_Figures_Tables/assets.csv": (
        "AssetID",
        ["Kind", "SourceIDs", "DataHash", "SpecPath", "GeneratorCommand", "CodeRevision", "OutputPath", "Caption", "Units", "Permission", "VisualReview", "WritingIDs"],
    ),
    "11_Writing/writing_registry.csv": (
        "WritingID",
        ["Document", "Section", "Topic", "ClaimIDs", "PaperIDs", "EvaluationIDs", "AssetIDs", "DraftPath", "Reviewer", "ReviewState", "Revision", "MissingEvidence"],
    ),
    "15_Archive/archive_manifest.csv": (
        "ArchiveItemID",
        ["ArchiveID", "ReleaseTag", "ItemType", "SourcePath", "StoredLocation", "Version", "SHA256", "Bytes", "Sensitivity", "License", "Retention", "RestoreEvidence", "SubmissionReceipt"],
    ),
    "16_Web_Demo/deployment_registry.csv": (
        "DeploymentID",
        ["Platform", "Tier", "URL", "AccessMode", "SourceCommit", "ImageDigest", "ModelID", "ExportHash", "PreprocessingID", "FeatureMapHash", "DataPolicyRecord", "ParityCheckPath", "SmokeCheckPath", "DeployedAt", "TakenDownAt"],
    ),
}

REQUIRED_DIRS = [
    "environment",
    "environment/data",
    "src/relapse_net",
    "tests",
    "01_Project_Management",
    "02_Literature",
    "03_Datasets",
    "04_Features_Endpoints",
    "05_Preprocessing",
    "06_Models",
    "07_Experiments",
    "08_Checkpoints",
    "09_Evaluation",
    "10_Figures_Tables",
    "11_Writing",
    "12_Documentation",
    "13_Automation",
    "14_Templates_Prompts",
    "15_Archive",
    "16_Web_Demo",
]


def validate_all(root: Path = ROOT) -> list[str]:
    errors: list[str] = []

    for rel_dir in REQUIRED_DIRS:
        dpath = root / rel_dir
        if not dpath.is_dir():
            errors.append(f"Missing directory: {rel_dir}")
        elif rel_dir != "environment/data" and not (dpath / "README.md").is_file():
            errors.append(f"Missing README.md contract in: {rel_dir}")

    for rel_path, (key_col, domain_cols) in REGISTRY_SCHEMAS.items():
        fpath = root / rel_path
        if not fpath.is_file():
            errors.append(f"Missing registry file: {rel_path}")
            continue
        expected_header = [key_col, *domain_cols, *GOVERNANCE_COLS]
        with fpath.open("r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            rows = list(reader)
        if not rows:
            errors.append(f"Empty registry file (missing header): {rel_path}")
            continue
        if rows[0] != expected_header:
            errors.append(f"Header mismatch in {rel_path}: got {rows[0]} expected {expected_header}")
            continue
        seen_ids: set[str] = set()
        for r_idx, row in enumerate(rows[1:], start=2):
            if len(row) != len(expected_header):
                errors.append(f"Column count mismatch in {rel_path}:{r_idx}")
                continue
            pk = row[0].strip()
            if not pk:
                errors.append(f"Blank primary key in {rel_path}:{r_idx}")
            elif pk in seen_ids:
                errors.append(f"Duplicate primary key '{pk}' in {rel_path}:{r_idx}")
            seen_ids.add(pk)
            if rel_path == "01_Project_Management/gates.csv":
                outcome = row[expected_header.index("Outcome")].strip()
                if outcome not in {"NOT ASSESSED", "PASS", "FAIL", "STALE"}:
                    errors.append(f"Invalid gate outcome '{outcome}' in {rel_path}:{r_idx}")
                if outcome == "PASS" and not row[expected_header.index("Approval")].strip():
                    errors.append(f"Gate PASS missing Approval evidence in {rel_path}:{r_idx}")

    for doc_name in ["CANCER_RELAPSE_RESEARCH_OPERATING_SYSTEM.md", "CANCER_RELAPSE_PROJECT_EXECUTION_BLUEPRINT.md"]:
        dpath = root / doc_name
        if not dpath.is_file():
            errors.append(f"Missing governing doc: {doc_name}")
            continue
        text = dpath.read_text(encoding="utf-8")
        for m in re.finditer(r"\[[^\]]+\]\((\./[^)#]+)", text):
            target = m.group(1)[2:].replace("%20", " ")
            if not (root / target).exists():
                errors.append(f"Broken relative file link in {doc_name}: {target}")

    return errors


def main() -> int:
    errs = validate_all()
    if errs:
        for e in errs:
            print(f"[ERROR] {e}", file=sys.stderr)
        return 1
    print(f"[OK] Validated {len(REGISTRY_SCHEMAS)} registries, {len(REQUIRED_DIRS)} folders, and planning links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
