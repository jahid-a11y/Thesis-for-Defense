"""Generate 04_Features_Endpoints/features.csv and leakage_firewall.csv from audited DS0001-0003 schemas."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# Tuple format:
# (Modality, DataType, Unit, ValidRange, LeakageStatus, TxConfoundingFlag, TransformRule, Rationale)
ONTOLOGY_SPEC: dict[tuple[str, str], tuple[str, str, str, str, str, str, str, str]] = {
    # ---------------- DS0001 (36 clinical cols + 2 omics matrices) ----------------
    ("DS0001", "PATIENT_ID"): ("Identifier", "identifier", "string", "MB-#### (2509 unique)", "Blocked_Identifier", "No", "Drop_From_X_GroupGraphOnly", "Patient linkage key (SPLIT####)"),
    ("DS0001", "SAMPLE_ID"): ("Identifier", "identifier", "string", "MB-#### (2509 unique)", "Blocked_Identifier", "No", "Drop_From_X_GroupGraphOnly", "Sample linkage key"),
    ("DS0001", "COHORT"): ("Identifier", "nominal", "cohort_id", "1..9", "Blocked_AdminSiteProxy", "No", "Drop_From_X_CohortArtifact", "Collection site/wave correlated with 529-block missingness"),
    ("DS0001", "RFS_MONTHS"): ("Target", "continuous", "months", "0..389.33 (4 <= 0)", "Blocked_TargetDuration", "No", "Endpoint_T_Primary", "Primary RFS follow-up duration target T"),
    ("DS0001", "RFS_STATUS"): ("Target", "binary", "status", "0:Not Recurred|1:Recurred", "Blocked_TargetEvent", "No", "Endpoint_E_Primary", "Primary RFS event indicator E"),
    ("DS0001", "OS_MONTHS"): ("Target", "continuous", "months", "0..355.20 (1 <= 0)", "Blocked_SecondaryOutcome", "No", "Endpoint_T_Competing_OS", "OS duration competing-risk target"),
    ("DS0001", "OS_STATUS"): ("Target", "binary", "status", "0:LIVING|1:DECEASED", "Blocked_SecondaryOutcome", "No", "Endpoint_E_Competing_OS", "OS status competing-risk target"),
    ("DS0001", "VITAL_STATUS"): ("Target", "nominal", "status", "Living|Died of Disease|Died of Other Causes", "Blocked_VitalOutcome", "No", "Endpoint_CompetingCause", "432 Not Recurred + Died of Other Causes competing event label"),
    ("DS0001", "CHEMOTHERAPY"): ("Clinical", "binary", "flag", "NO|YES", "Conditional_TreatmentConfounder", "Yes_High_AdjuvantConfound_21pctWESBlock", "Exclude_Primary_X_Include_Sensitivity_UD04", "Adjuvant chemo indicator; missing in all 529 WES-only cases"),
    ("DS0001", "HORMONE_THERAPY"): ("Clinical", "binary", "flag", "NO|YES", "Conditional_TreatmentConfounder", "Yes_High_AdjuvantConfound_21pctWESBlock", "Exclude_Primary_X_Include_Sensitivity_UD04", "Adjuvant endocrine indicator; confounded by ER+ & 529 block"),
    ("DS0001", "RADIO_THERAPY"): ("Clinical", "binary", "flag", "NO|YES", "Conditional_TreatmentConfounder", "Yes_High_AdjuvantConfound_21pctWESBlock", "Exclude_Primary_X_Include_Sensitivity_UD04", "Adjuvant RT indicator; post-surgery assignment & 529 block"),
    ("DS0001", "BREAST_SURGERY"): ("Clinical", "nominal", "procedure", "BREAST CONSERVING|MASTECTOMY", "Conditional_TreatmentConfounder", "Yes_Moderate_SurgicalConfound", "Exclude_Primary_X_Include_Sensitivity_UD04", "Surgical procedure correlated with tumor size & period"),
    ("DS0001", "SEX"): ("Clinical", "binary", "sex", "Female (100% constant)", "Blocked_ZeroVariance", "No", "Drop_ZeroVariance_ConstantFemale", "All 2509 METABRIC rows Female; zero information"),
    ("DS0001", "CANCER_TYPE"): ("Clinical", "nominal", "term", "Breast Cancer (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "Constant study cancer type"),
    ("DS0001", "SAMPLE_TYPE"): ("Clinical", "nominal", "term", "Primary (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "All METABRIC samples primary"),
    ("DS0001", "AGE_AT_DIAGNOSIS"): ("Clinical", "continuous", "years", "21.93..96.29", "Allowed_Predictor", "No", "TrainMedianOrMICE_MissingFlag_StandardScale", "Baseline host age at diagnosis"),
    ("DS0001", "TUMOR_SIZE"): ("Clinical", "continuous", "mm", "1..182", "Allowed_Predictor", "No", "Log1p_TrainImpute_MissingFlag_StandardScale", "Primary invasive tumor diameter (NPI component)"),
    ("DS0001", "LYMPH_NODES_EXAMINED_POSITIVE"): ("Clinical", "continuous", "count", "0..45", "Allowed_Predictor", "No", "Log1p_TrainImpute_MissingFlag_StandardScale", "Positive regional lymph nodes (NPI component)"),
    ("DS0001", "NPI"): ("Clinical", "continuous", "score", "1.0..7.2", "Allowed_Predictor_CollinearFlag", "No", "TrainImpute_MissingFlag_StandardScale_GroupSHAP", "Nottingham Prognostic Index = 0.2*Size(cm)+LN+Grade"),
    ("DS0001", "GRADE"): ("Clinical", "ordinal", "grade", "1|2|3", "Allowed_Predictor", "No", "OrdinalOrEmbedding_MissingToken", "Histologic grade (NPI component)"),
    ("DS0001", "TUMOR_STAGE"): ("Clinical", "ordinal", "stage", "0|1|2|3|4", "Allowed_Predictor", "No", "OrdinalOrEmbedding_MissingToken_MissingFlag", "Clinical/pathologic stage (28.74% missing)"),
    ("DS0001", "CELLULARITY"): ("Clinical", "ordinal", "level", "Low|Moderate|High", "Allowed_Predictor", "No", "OrdinalOrEmbedding_MissingToken", "Tumor cellularity (23.60% missing)"),
    ("DS0001", "INFERRED_MENOPAUSAL_STATE"): ("Clinical", "binary", "state", "Pre|Post", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken", "Menopausal status (21.08% missing)"),
    ("DS0001", "LATERALITY"): ("Clinical", "nominal", "side", "Left|Right", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken", "Tumor laterality (25.47% missing)"),
    ("DS0001", "HISTOLOGICAL_SUBTYPE"): ("Clinical", "nominal", "subtype", "8 histologic classes", "Allowed_Predictor_CollinearFlag", "No", "NominalEmbedding_CanonicalHistology_Step016Audit", "Histologic type (overlaps ONCOTREE_CODE / CANCER_TYPE_DETAILED)"),
    ("DS0001", "CANCER_TYPE_DETAILED"): ("Clinical", "nominal", "subtype", "8 detailed terms", "Blocked_RedundantCollinearDuplicate", "No", "Drop_RedundantWith_ONCOTREE_CODE", "Exact 1:1 redundant text expansion of ONCOTREE_CODE"),
    ("DS0001", "ONCOTREE_CODE"): ("Clinical", "nominal", "code", "BRCA|BREAST|IDC|ILC|IMMC|MBC|etc", "Allowed_Predictor", "No", "NominalEmbedding_RareCollapse", "Canonical OncoTree pathology code"),
    ("DS0001", "ER_STATUS"): ("Molecular", "binary", "status", "Positive|Negative", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken", "Estrogen receptor clinical call (harmonized Modality B biomarker)"),
    ("DS0001", "ER_IHC"): ("Molecular", "binary", "status", "Positive(typo Positve)|Negative", "Allowed_Predictor_NeedsTypoFix", "No", "Normalize_Positve_To_Positive_Step016VerifyVsER", "ER IHC call; contains literal typo Positve in 1817 rows"),
    ("DS0001", "PR_STATUS"): ("Molecular", "binary", "status", "Positive|Negative", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken", "Progesterone receptor status (21.08% missing)"),
    ("DS0001", "HER2_STATUS"): ("Molecular", "binary", "status", "Positive|Negative", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken", "HER2 clinical status (21.08% missing)"),
    ("DS0001", "HER2_SNP6"): ("Molecular", "ordinal", "cnv_call", "LOSS|NEUTRAL|GAIN|UNDEF", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken", "ERBB2 SNP6 copy-number gain/loss assay"),
    ("DS0001", "THREEGENE"): ("Molecular", "nominal", "subtype", "4 3-gene classes", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken", "3-gene proliferation/receptor subtype (29.69% missing)"),
    ("DS0001", "CLAUDIN_SUBTYPE"): ("Molecular", "nominal", "pam50", "LumA|LumB|Her2|Basal|Normal|claudin-low|NC", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken_CrossCohortPAM50", "PAM50 + Claudin-low intrinsic molecular subtype"),
    ("DS0001", "INTCLUST"): ("Molecular", "nominal", "cluster", "1..10 (4ER+|4ER-)", "Allowed_Predictor", "No", "NominalEmbedding_MissingToken", "METABRIC Integrative Cluster 1-10"),
    ("DS0001", "TMB_NONSYNONYMOUS"): ("Molecular", "continuous", "mut_per_mb", "0..104.60", "Allowed_Predictor", "No", "Log1p_StandardScale", "Nonsynonymous tumor mutational burden"),

    # ---------------- DS0002 (56 clinical cols + 2 omics matrices) ----------------
    ("DS0002", "PATIENT_ID"): ("Identifier", "identifier", "string", "TCGA-XX-XXXX (1084 unique)", "Blocked_Identifier", "No", "Drop_From_X_GroupGraphOnly", "TCGA patient linkage key"),
    ("DS0002", "SAMPLE_ID"): ("Identifier", "identifier", "string", "TCGA-XX-XXXX-01 (1084 unique)", "Blocked_Identifier", "No", "Drop_From_X_GroupGraphOnly", "TCGA primary sample linkage key"),
    ("DS0002", "OTHER_PATIENT_ID"): ("Identifier", "identifier", "uuid", "1084 unique UUIDs", "Blocked_Identifier", "No", "Drop_From_X", "GDC patient UUID"),
    ("DS0002", "FORM_COMPLETION_DATE"): ("Identifier", "nominal", "date", "314 clinical form dates", "Blocked_AdminLeakageRisk", "No", "Drop_From_X", "Abstraction date correlated with era/follow-up length"),
    ("DS0002", "DAYS_TO_INITIAL_PATHOLOGIC_DIAGNOSIS"): ("Identifier", "continuous", "days", "0 (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "Constant 0 reference index"),
    ("DS0002", "INFORMED_CONSENT_VERIFIED"): ("Identifier", "binary", "flag", "Yes (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "Constant Yes consent field"),
    ("DS0002", "CANCER_TYPE_ACRONYM"): ("Identifier", "nominal", "code", "BRCA (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "Constant TCGA BRCA code"),
    ("DS0002", "CANCER_TYPE"): ("Clinical", "nominal", "term", "Breast Cancer (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "Constant study cancer type"),
    ("DS0002", "TUMOR_TISSUE_SITE"): ("Clinical", "nominal", "site", "Breast (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "Constant anatomical organ"),
    ("DS0002", "SAMPLE_TYPE"): ("Clinical", "nominal", "term", "Primary (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "All 1084 samples primary"),
    ("DS0002", "SOMATIC_STATUS"): ("Molecular", "nominal", "term", "Matched (100% constant)", "Blocked_ConstantAdmin", "No", "Drop_ZeroVariance", "Matched tumor-normal indicator"),
    ("DS0002", "TISSUE_SOURCE_SITE_CODE"): ("Identifier", "nominal", "code", "40 TSS codes", "Blocked_AdminSiteProxy", "No", "Drop_BatchSiteArtifact", "TCGA collection hospital code"),
    ("DS0002", "TISSUE_SOURCE_SITE"): ("Identifier", "nominal", "hospital", "40 TSS names", "Blocked_AdminSiteProxy", "No", "Drop_BatchSiteArtifact", "TCGA collection hospital name"),
    ("DS0002", "TISSUE_PROSPECTIVE_COLLECTION_INDICATOR"): ("Identifier", "binary", "flag", "No|Yes", "Blocked_AdminCollectionFlag", "No", "Drop_AdminFlag", "Collection protocol indicator"),
    ("DS0002", "TISSUE_RETROSPECTIVE_COLLECTION_INDICATOR"): ("Identifier", "binary", "flag", "No|Yes", "Blocked_AdminCollectionFlag", "No", "Drop_AdminFlag", "Collection protocol indicator"),
    ("DS0002", "IN_PANCANPATHWAYS_FREEZE"): ("Identifier", "binary", "flag", "No|Yes", "Blocked_AdminCurationFlag", "No", "Drop_AdminFlag", "PanCan curation flag"),
    ("DS0002", "AJCC_STAGING_EDITION"): ("Identifier", "ordinal", "edition", "3RD..7TH", "Blocked_AdminVersionFlag", "No", "Drop_AdminVersion_KeepForStep016Audit", "AJCC edition metadata (useful only for staging audit)"),
    ("DS0002", "OS_STATUS"): ("Target", "binary", "status", "0:LIVING|1:DECEASED", "Blocked_SecondaryOutcome", "No", "Endpoint_E_OS", "Overall survival status target"),
    ("DS0002", "OS_MONTHS"): ("Target", "continuous", "months", "0..282.90", "Blocked_SecondaryOutcome", "No", "Endpoint_T_OS", "Overall survival duration target"),
    ("DS0002", "DSS_STATUS"): ("Target", "binary", "status", "0:ALIVE OR DEAD TUMOR FREE|1:DEAD WITH TUMOR", "Blocked_SecondaryOutcome", "No", "Endpoint_E_DSS", "Disease-specific survival event"),
    ("DS0002", "DSS_MONTHS"): ("Target", "continuous", "months", "0..282.90", "Blocked_SecondaryOutcome", "No", "Endpoint_T_DSS", "Disease-specific survival duration"),
    ("DS0002", "DFS_STATUS"): ("Target", "binary", "status", "0:DiseaseFree|1:Recurred/Progressed", "Blocked_TargetEvent", "No", "Endpoint_E_DFS_External", "TCGA disease-free recurrence endpoint"),
    ("DS0002", "DFS_MONTHS"): ("Target", "continuous", "months", "0..281.29", "Blocked_TargetDuration", "No", "Endpoint_T_DFS_External", "TCGA DFS duration endpoint"),
    ("DS0002", "PFS_STATUS"): ("Target", "binary", "status", "0:CENSORED|1:PROGRESSION", "Blocked_TargetEvent", "No", "Endpoint_E_PFS_External", "TCGA progression-free interval event"),
    ("DS0002", "PFS_MONTHS"): ("Target", "continuous", "months", "0..281.29", "Blocked_TargetDuration", "No", "Endpoint_T_PFS_External", "TCGA PFI/PFS duration endpoint"),
    ("DS0002", "DAYS_LAST_FOLLOWUP"): ("Target", "continuous", "days", "-31..>8000", "Blocked_PostBaselineProxy", "No", "HARD_BLOCK_FollowUpLeakage", "Days to last follow-up = direct survival time leak"),
    ("DS0002", "NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT"): ("Target", "binary", "flag", "No|Yes", "Blocked_PostBaselineProxy", "No", "HARD_BLOCK_RelapseLeakage", "Post-baseline recurrence event indicator (severe RF06 leakage)"),
    ("DS0002", "PERSON_NEOPLASM_CANCER_STATUS"): ("Target", "binary", "status", "Tumor Free|With Tumor", "Blocked_PostBaselineProxy", "No", "HARD_BLOCK_OutcomeStatusLeakage", "Patient tumor status at last contact (severe RF06 leakage)"),
    ("DS0002", "GRADE"): ("Clinical", "ordinal", "grade", "ALL MISSING (100%)", "Blocked_EmptyColumn", "No", "Drop_100pctMissing_HarmonizeAbsent", "100% missing in TCGA PanCan 2018"),
    ("DS0002", "WEIGHT"): ("Clinical", "continuous", "kg", "ALL MISSING (100%)", "Blocked_EmptyColumn", "No", "Drop_100pctMissing", "100% missing in TCGA PanCan 2018"),
    ("DS0002", "RADIATION_THERAPY"): ("Clinical", "binary", "flag", "No|Yes", "Conditional_TreatmentConfounder", "Yes_High_AdjuvantConfound", "Exclude_Primary_X_Include_Sensitivity_UD04", "Adjuvant radiotherapy; exclude in baseline model"),
    ("DS0002", "HISTORY_NEOADJUVANT_TRTYN"): ("Clinical", "binary", "flag", "No|Yes (6 Yes)", "Conditional_TreatmentConfounder", "Yes_NeoadjuvantTranscriptomeShift", "UD04_OptionA_ExcludePrimary1016_KeepSensitivity1053", "Neoadjuvant therapy alters surgical RNA (n=6); excluded in Option A 1016"),
    ("DS0002", "SEX"): ("Clinical", "binary", "sex", "Female (1072)|Male (12)", "Conditional_CohortEligibilityAudit", "No", "UD04_OptionA_FemalePrimary1016_Sensitivity1053", "12 Male excluded in Option A clean 1016; included in 1053 sensitivity"),
    ("DS0002", "RACE"): ("Clinical", "nominal", "category", "4 categories", "Conditional_SubgroupAuditOnly", "No", "FairnessAudit_UD16_NotBiologicalDriver", "Fairness/subgroup stratification variable (UD16)"),
    ("DS0002", "ETHNICITY"): ("Clinical", "nominal", "category", "2 categories", "Conditional_SubgroupAuditOnly", "No", "FairnessAudit_UD16_NotBiologicalDriver", "Fairness/subgroup stratification variable (UD16)"),
    ("DS0002", "GENETIC_ANCESTRY_LABEL"): ("Molecular", "nominal", "ancestry", "10 labels (ADMIX/AFR/EAS/EUR)", "Conditional_SubgroupAuditOnly", "No", "FairnessAudit_UD16_NotBiologicalDriver", "Genomic ancestry fairness metadata (UD16)"),
    ("DS0002", "AGE"): ("Clinical", "continuous", "years", "26..90", "Allowed_Predictor", "No", "TrainScale_HarmonizeWith_AGE_AT_DIAGNOSIS", "Patient age at diagnosis (harmonizes w/ METABRIC/SCAN-B)"),
    ("DS0002", "DAYS_TO_BIRTH"): ("Clinical", "continuous", "days", "-32872..-9496", "Blocked_RedundantCollinearDuplicate", "No", "Drop_RedundantWith_AGE", "Exact negative days transformation of AGE"),
    ("DS0002", "PRIOR_DX"): ("Clinical", "binary", "flag", "No|Yes", "Allowed_Predictor_AuditFlag", "No", "NominalEmbedding_Or_SensitivityExclusion", "Prior malignancy before index BRCA diagnosis"),
    ("DS0002", "AJCC_PATHOLOGIC_TUMOR_STAGE"): ("Clinical", "ordinal", "stage", "STAGE I..IV + X", "Allowed_Predictor_EligibilityFlag", "No", "UD04_OptionA_ExcludeStageIV_In1016_Sensitivity1053", "19 STAGE IV excluded in Option A 1016; retained in 1053 sensitivity"),
    ("DS0002", "PATH_T_STAGE"): ("Clinical", "ordinal", "t_stage", "T1..T4D + TX", "Allowed_Predictor", "No", "OrdinalBucket_CrossCohortSizeProxy", "Pathologic T stage (proxy for tumor size when mm absent)"),
    ("DS0002", "PATH_N_STAGE"): ("Clinical", "ordinal", "n_stage", "N0..N3C + NX", "Allowed_Predictor", "No", "OrdinalBucket_CrossCohortLNProxy", "Pathologic N stage (proxy for nodal burden)"),
    ("DS0002", "PATH_M_STAGE"): ("Clinical", "ordinal", "m_stage", "M0|M1|MX|CM0 (I+)", "Allowed_Predictor_EligibilityFlag", "No", "UD04_OptionA_ExcludeM1_In1016_Sensitivity1053", "21 M1 excluded in Option A 1016 (17 PFS events); sensitivity in 1053"),
    ("DS0002", "PRIMARY_LYMPH_NODE_PRESENTATION_ASSESSMENT"): ("Clinical", "binary", "flag", "No|Yes", "Allowed_Predictor_OptionalAdmin", "No", "AuditMissingness_33pctMissing", "Lymph node assessment indicator"),
    ("DS0002", "ONCOTREE_CODE"): ("Clinical", "nominal", "code", "IDC|ILC|BRCNOS|IMMC|MBC|BRCA", "Allowed_Predictor", "No", "NominalEmbedding_HarmonizeWith_DS0001", "Canonical OncoTree histology"),
    ("DS0002", "CANCER_TYPE_DETAILED"): ("Clinical", "nominal", "subtype", "6 detailed strings", "Blocked_RedundantCollinearDuplicate", "No", "Drop_RedundantWith_ONCOTREE_CODE", "Redundant text expansion of ONCOTREE_CODE"),
    ("DS0002", "TUMOR_TYPE"): ("Clinical", "nominal", "subtype", "9 histology strings", "Blocked_RedundantCollinearDuplicate", "No", "Drop_RedundantWith_ONCOTREE_CODE", "Histology string overlapping ONCOTREE_CODE/ICD_O_3_HISTOLOGY"),
    ("DS0002", "ICD_10"): ("Clinical", "nominal", "icd10", "7 C50.x codes", "Allowed_Predictor", "No", "NominalEmbedding_Subsite", "Anatomical breast subsite code"),
    ("DS0002", "ICD_O_3_SITE"): ("Clinical", "nominal", "icdo3_site", "6 C50.x codes", "Blocked_RedundantCollinearDuplicate", "No", "Drop_RedundantWith_ICD_10", "Duplicates ICD_10 anatomical breast subsite"),
    ("DS0002", "ICD_O_3_HISTOLOGY"): ("Clinical", "nominal", "icdo3_hist", "22 morph codes", "Allowed_Predictor_Secondary", "No", "AuditCollinearityWith_ONCOTREE_CODE", "ICD-O-3 morphology code (overlaps ONCOTREE_CODE)"),
    ("DS0002", "SUBTYPE"): ("Molecular", "nominal", "pam50", "BRCA_LumA|LumB|Basal|Her2|Normal", "Allowed_Predictor", "No", "Strip_BRCA_Prefix_MapToCanonicalPAM50", "PAM50 subtype harmonizable across all 3 cohorts"),
    ("DS0002", "TMB_NONSYNONYMOUS"): ("Molecular", "continuous", "mut_per_mb", "0..180.83", "Allowed_Predictor", "No", "Log1p_StandardScale", "Nonsynonymous TMB harmonizable w/ METABRIC"),
    ("DS0002", "ANEUPLOIDY_SCORE"): ("Molecular", "continuous", "score", "0..35", "Allowed_Predictor", "No", "TrainImpute_StandardScale", "Chromosomal arm aneuploidy score"),
    ("DS0002", "TBL_SCORE"): ("Molecular", "continuous", "score", "0..>350", "Allowed_Predictor", "No", "Log1p_StandardScale", "Tumor break load score"),
    ("DS0002", "MSI_SCORE_MANTIS"): ("Molecular", "continuous", "score", "0.217..0.828", "Allowed_Predictor", "No", "TrainImpute_StandardScale", "MANTIS microsatellite instability score"),
    ("DS0002", "MSI_SENSOR_SCORE"): ("Molecular", "continuous", "score", "0..32.92", "Allowed_Predictor", "No", "Log1p_StandardScale", "MSIsensor score"),

    # ---------------- DS0003 (28 series matrix cols + 1 omics matrix) ----------------
    ("DS0003", "GEO_GSM"): ("Identifier", "identifier", "string", "GSM####### (3409 unique)", "Blocked_Identifier", "No", "Drop_From_X_GroupGraphOnly", "NCBI GEO sample accession"),
    ("DS0003", "SAMPLE_TITLE"): ("Identifier", "identifier", "string", "S######[*repl] (3409 unique)", "Blocked_Identifier", "No", "Drop_136_ReplSuffix_BeforeSplit", "Sample title carrying *repl technical replicate flag"),
    ("DS0003", "scan-b external id"): ("Identifier", "identifier", "string", "3409 series / 3273 base patients", "Blocked_Identifier", "No", "Drop_From_X_GroupGraphOnly", "SCAN-B patient tracking ID"),
    ("DS0003", "PLATFORM"): ("Identifier", "nominal", "platform", "GPL11154|GPL18573", "Blocked_BatchSiteProxy", "No", "SubgroupBatchAudit_DropFromX", "Sequencing platform batch (HiSeq 2000 vs NextSeq 500)"),
    ("DS0003", "instrument model"): ("Identifier", "nominal", "instrument", "HiSeq 2000|NextSeq 500", "Blocked_BatchSiteProxy", "No", "SubgroupBatchAudit_DropFromX", "Sequencing instrument batch artifact"),
    ("DS0003", "overall survival days"): ("Target", "continuous", "days", "56..2474 (0 <= 0)", "Blocked_SecondaryOutcome", "No", "Endpoint_T_OS_External_Div30.4375", "SCAN-B external OS follow-up duration in days (NO RFS)"),
    ("DS0003", "overall survival event"): ("Target", "binary", "event", "0|1 (336/3273 deduped)", "Blocked_SecondaryOutcome", "No", "Endpoint_E_OS_External", "SCAN-B external OS event indicator"),
    ("DS0003", "endocrine treated"): ("Clinical", "binary", "flag", "0|1", "Conditional_TreatmentConfounder", "Yes_High_AdjuvantConfound", "Exclude_Primary_X_Include_Sensitivity_UD04", "Adjuvant endocrine indicator"),
    ("DS0003", "chemo treated"): ("Clinical", "binary", "flag", "0|1", "Conditional_TreatmentConfounder", "Yes_High_AdjuvantConfound", "Exclude_Primary_X_Include_Sensitivity_UD04", "Adjuvant chemo indicator"),
    ("DS0003", "age at diagnosis"): ("Clinical", "continuous", "years", "24..96", "Allowed_Predictor", "No", "TrainScale_HarmonizeWith_AGE_AT_DIAGNOSIS", "Baseline patient age"),
    ("DS0003", "tumor size"): ("Clinical", "continuous", "mm", "0..126 (5 values == 0)", "Allowed_Predictor", "No", "FlagZeroSize_Log1p_ComputableNPI", "Tumor size mm (harmonizes w/ METABRIC & feeds NPI)"),
    ("DS0003", "lymph node group"): ("Clinical", "ordinal", "group", "NodeNegative|SubMicroMet|1to3|4toX", "Allowed_Predictor", "No", "MapOrdinalLNStage_HarmonizeWith_DS0001_02", "Lymph node burden group (feeds computable NPI)"),
    ("DS0003", "lymph node status"): ("Clinical", "binary", "status", "NodeNegative|NodePositive", "Allowed_Predictor_CollinearFlag", "No", "RedundantWith_lymph_node_group_Audit", "Binary collapse of lymph node group"),
    ("DS0003", "nhg"): ("Clinical", "ordinal", "grade", "G1|G2|G3", "Allowed_Predictor", "No", "Strip_G_Prefix_MapToGrade_1_2_3", "Nottingham histologic grade (harmonizes w/ METABRIC GRADE)"),
    ("DS0003", "er status"): ("Molecular", "binary", "status", "0|1", "Allowed_Predictor", "No", "Map_1Pos_0Neg_MissingToken", "Clinical ER IHC status"),
    ("DS0003", "pgr status"): ("Molecular", "binary", "status", "0|1", "Allowed_Predictor", "No", "Map_1Pos_0Neg_MissingToken", "Clinical PR IHC status"),
    ("DS0003", "her2 status"): ("Molecular", "binary", "status", "0|1", "Allowed_Predictor", "No", "Map_1Pos_0Neg_MissingToken", "Clinical HER2 status"),
    ("DS0003", "ki67 status"): ("Molecular", "binary", "status", "0|1 (53.33% missing)", "Allowed_Predictor_HighMissing", "No", "Include_MissingToken_Or_DropInSharedTransfer", "Ki67 IHC (53.33% missing; absent in DS0001/02)"),
    ("DS0003", "pam50 subtype"): ("Molecular", "nominal", "pam50", "LumA|LumB|Basal|Her2|Normal", "Allowed_Predictor", "No", "NominalEmbedding_CrossCohortPAM50", "PAM50 subtype (0% missing; 1:1 w/ DS0001/02)"),
    ("DS0003", "er prediction mgc"): ("Molecular", "binary", "derived_score", "0|1", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Derived from RNA-seq expression; circular w/ mRNA branch"),
    ("DS0003", "pgr prediction mgc"): ("Molecular", "binary", "derived_score", "0|1", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Derived from RNA-seq expression; circular w/ mRNA branch"),
    ("DS0003", "her2 prediction mgc"): ("Molecular", "binary", "derived_score", "0|1", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Derived from RNA-seq expression; circular w/ mRNA branch"),
    ("DS0003", "ki67 prediction mgc"): ("Molecular", "binary", "derived_score", "0|1", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Derived from RNA-seq expression; circular w/ mRNA branch"),
    ("DS0003", "nhg prediction mgc"): ("Molecular", "nominal", "derived_score", "1..3", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Derived from RNA-seq expression; circular w/ mRNA branch"),
    ("DS0003", "er prediction sgc"): ("Molecular", "binary", "derived_score", "0|1", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Single-gene ESR1 classifier derived from RNA-seq"),
    ("DS0003", "pgr prediction sgc"): ("Molecular", "binary", "derived_score", "0|1", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Single-gene PGR classifier derived from RNA-seq"),
    ("DS0003", "her2 prediction sgc"): ("Molecular", "binary", "derived_score", "0|1", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Single-gene ERBB2 classifier derived from RNA-seq"),
    ("DS0003", "ki67 prediction sgc"): ("Molecular", "binary", "derived_score", "0|1", "Blocked_DerivedCircularProxy", "No", "Drop_CircularRNAseqDerivedClassifier", "Single-gene MKI67 classifier derived from RNA-seq"),
}

OMICS_ROWS = [
    ("DS0001", "MRNA_ILLUMINA_ZSCORES", "21.08%(529_samples);0.00%(16_cells)", "Molecular", "high_dim_omics", "z_score_ref_diploid", "-10.23..34.75 (20384 unique genes)", "Allowed_Predictor_RegimeA", "No", "Resolve219DupGenes_TrainOnlyVarianceOrSharedFilter", "DS0001 primary transcriptomics tensor (Regime A D_mol >> D_clin)"),
    ("DS0001", "CNA_DISCRETE_GISTIC", "13.39%(336_samples);0.005%(2356_cells)", "Molecular", "high_dim_omics", "gistic_call", "{-2,-1,0,1,2} (22542 unique genes)", "Allowed_Predictor_RegimeA", "No", "Resolve2DupGenes_TrainOnlyVarianceOrSharedFilter", "DS0001 primary copy-number tensor (Regime A D_mol >> D_clin)"),
    ("DS0002", "MRNA_SEQ_V2_RSEM_ZSCORES", "0.18%(2_samples);2.23%(494474_cells)", "Molecular", "high_dim_omics", "z_score_ref_diploid", "-5.21..38010.11 (20430 unique genes)", "Allowed_Predictor_RegimeA", "No", "Filter457Gt50pctNaNGenes_ClipOutliers_Shared18725", "DS0002 external mRNA z-score tensor; extreme 38010 outlier winsorize"),
    ("DS0002", "CNA_DISCRETE_GISTIC", "1.29%(14_samples);0.00%(0_cells)", "Molecular", "high_dim_omics", "gistic_call", "{-2,-1,0,1,2} (25087 unique genes)", "Allowed_Predictor_RegimeA", "No", "Resolve41DupGenes_AlignShared21996WithDS0001", "DS0002 external CNA tensor (21996 shared w/ DS0001)"),
    ("DS0003", "RNASEQ_LOG2_FPKM_TRANSFORMED", "0.00%(0_cells)", "Molecular", "high_dim_omics", "log2(FPKM+0.1)", "-3.32..25.00 (30865 unique genes)", "Allowed_Predictor_RegimeA", "No", "Drop136ReplCols_TrainCohortScale_AlignShared18505", "DS0003 external RNA-seq tensor (zero CNA -> block dropout benchmark)"),
]

MAP_DISPOSITION = {
    "Blocked_Identifier": ("HARD_BLOCKED_IDENTIFIER", "Identifier_Linkage"),
    "Blocked_AdminSiteProxy": ("HARD_BLOCKED_IDENTIFIER_OR_ADMIN", "Site_Batch_Artifact"),
    "Blocked_AdminCollectionFlag": ("HARD_BLOCKED_IDENTIFIER_OR_ADMIN", "Admin_Collection_Flag"),
    "Blocked_AdminCurationFlag": ("HARD_BLOCKED_IDENTIFIER_OR_ADMIN", "Admin_Curation_Flag"),
    "Blocked_AdminVersionFlag": ("HARD_BLOCKED_IDENTIFIER_OR_ADMIN", "Admin_Staging_Metadata"),
    "Blocked_AdminLeakageRisk": ("HARD_BLOCKED_IDENTIFIER_OR_ADMIN", "Temporal_Abstraction_Date"),
    "Blocked_BatchSiteProxy": ("HARD_BLOCKED_IDENTIFIER_OR_ADMIN", "Sequencing_Batch_Artifact"),
    "Blocked_ConstantAdmin": ("HARD_BLOCKED_CONSTANT_OR_EMPTY", "Zero_Variance_Constant"),
    "Blocked_ZeroVariance": ("HARD_BLOCKED_CONSTANT_OR_EMPTY", "Zero_Variance_Constant"),
    "Blocked_EmptyColumn": ("HARD_BLOCKED_CONSTANT_OR_EMPTY", "100pct_Missing_Empty"),
    "Blocked_RedundantCollinearDuplicate": ("HARD_BLOCKED_REDUNDANT_ALIAS", "Exact_Collinear_Redundant"),
    "Blocked_DerivedCircularProxy": ("HARD_BLOCKED_DERIVED_CIRCULAR", "Circular_Expression_Derived_Score"),
    "Blocked_TargetDuration": ("HARD_BLOCKED_TARGET", "Primary_Survival_Duration_Y"),
    "Blocked_TargetEvent": ("HARD_BLOCKED_TARGET", "Primary_Survival_Event_Y"),
    "Blocked_SecondaryOutcome": ("HARD_BLOCKED_TARGET", "Secondary_Competing_Outcome_Y"),
    "Blocked_VitalOutcome": ("HARD_BLOCKED_TARGET", "Vital_CauseOfDeath_Outcome_Y"),
    "Blocked_PostBaselineProxy": ("HARD_BLOCKED_POST_BASELINE_PROXY", "PostBaseline_FollowUp_Outcome_Leak"),
    "Conditional_TreatmentConfounder": ("CONDITIONAL_TREATMENT_CONFOUNDER", "Adjuvant_Or_Neoadjuvant_Confounding"),
    "Conditional_CohortEligibilityAudit": ("DEMOGRAPHIC_ELIGIBILITY_AUDIT", "Cohort_Eligibility_Sex_Filter"),
    "Conditional_SubgroupAuditOnly": ("DEMOGRAPHIC_ELIGIBILITY_AUDIT", "UD16_Subgroup_Fairness_Audit_Metadata"),
}

EXTRA_ALIASES = {
    "RFS_MONTHS": "Relapse Free Status (Months);relapse_free_status_months",
    "RFS_STATUS": "Relapse Free Status;relapse_free_status",
    "OS_MONTHS": "Overall Survival (Months);overall_survival_months",
    "OS_STATUS": "Overall Survival Status;overall_survival_status",
    "VITAL_STATUS": "Patient's Vital Status;patients_vital_status;Death from Cancer;death_from_cancer",
    "PATIENT_ID": "Patient ID;patient_id",
    "SAMPLE_ID": "Sample ID;sample_id",
    "COHORT": "Cohort",
    "CHEMOTHERAPY": "Chemotherapy",
    "HORMONE_THERAPY": "Hormone Therapy",
    "RADIO_THERAPY": "Radio Therapy",
    "BREAST_SURGERY": "Type of Breast Surgery",
}


def read_cbioportal_cols(folder: Path) -> list[tuple[str, str]]:
    with (folder / "data_clinical_patient.txt").open(encoding="utf-8") as f:
        pr = list(csv.DictReader([l for l in f if not l.startswith("#")], delimiter="\t"))
    with (folder / "data_clinical_sample.txt").open(encoding="utf-8") as f:
        sr = list(csv.DictReader([l for l in f if not l.startswith("#")], delimiter="\t"))
    seen: dict[str, str] = {}
    for rows in (pr, sr):
        for c in rows[0].keys():
            miss = sum(1 for r in rows if r[c].strip() in ("", "NA", "[Not Available]"))
            pct = f"{100.0 * miss / len(rows):.2f}%"
            if c not in seen:
                seen[c] = pct
    return list(seen.items())


def build(root: Path = ROOT) -> tuple[int, int]:
    metrics = json.loads((root / "03_Datasets/reports/step013_eda_metrics.json").read_text(encoding="utf-8"))
    ds1_cols = read_cbioportal_cols(root / "03_Datasets/raw/DS0001_brca_metabric")
    ds2_cols = read_cbioportal_cols(root / "03_Datasets/raw/DS0002_brca_tcga_pancan_2018")
    ds3_cols = [
        (c, f"{metrics['DS0003']['clinical_summary']['missingness'][c]['pct']:.2f}%")
        for c in metrics["DS0003"]["clinical_summary"]["cols"]
    ]

    for dsid, cols in [("DS0001", ds1_cols), ("DS0002", ds2_cols), ("DS0003", ds3_cols)]:
        missing = [c for c, _ in cols if (dsid, c) not in ONTOLOGY_SPEC]
        if missing:
            raise ValueError(f"Unclassified raw columns in {dsid}: {missing}")

    feat_header = [
        "FeatureID", "ColumnName", "Modality", "DataType", "Unit", "ValidRange",
        "MissingRateTrain", "LeakageStatus", "TreatmentConfoundingFlag",
        "TransformRule", "ClinicalApprover", "FeatureReleaseID",
        "Owner", "Version", "Status", "Created", "Updated", "EvidencePath",
    ]
    feat_rows: list[list[str]] = []
    fw_rows: list[list[str]] = []
    fid = 1
    fwid = 1

    for dsid, cols in [("DS0001", ds1_cols), ("DS0002", ds2_cols), ("DS0003", ds3_cols)]:
        for name, pct in cols:
            mod, dt, unit, vrange, lstat, txflag, trule, note = ONTOLOGY_SPEC[(dsid, name)]
            feat_rows.append([
                f"FEAT{fid:04d}", name, mod, dt, unit, vrange, f"PreSplit_RawMissing:{pct}",
                lstat, txflag, trule, "Confirmed_Jahidul_And_Supervisor_G05_2026-11-28",
                f"Pending_STEP018 ({dsid})", "Jahidul Islam", "v1.0.0", f"{dsid}:{lstat}",
                "2026-11-28", "2026-11-28", "04_Features_Endpoints/biological_reference.md",
            ])
            fid += 1
            if lstat in MAP_DISPOSITION:
                disp, cat = MAP_DISPOSITION[lstat]
                fw_rows.append([
                    f"FW{fwid:04d}", dsid, name, disp, cat, note, txflag,
                    EXTRA_ALIASES.get(name, name), "exact_or_normalized_alias",
                ])
                fwid += 1

    for dsid, name, pct, mod, dt, unit, vrange, lstat, txflag, trule, note in OMICS_ROWS:
        feat_rows.append([
            f"FEAT{fid:04d}", name, mod, dt, unit, vrange, f"PreSplit_RawMissing:{pct}",
            lstat, txflag, trule, "Confirmed_Jahidul_And_Supervisor_G05_2026-11-28",
            f"Pending_STEP018 ({dsid})", "Jahidul Islam", "v1.0.0", f"{dsid}:{lstat}",
            "2026-11-28", "2026-11-28", "04_Features_Endpoints/biological_reference.md",
        ])
        fid += 1

    universal_rules = [
        ("PATIENT_ID", "HARD_BLOCKED_IDENTIFIER", "Identifier_Linkage", "Universal patient ID never permitted in X", "No", "Patient ID;patient_id"),
        ("SAMPLE_ID", "HARD_BLOCKED_IDENTIFIER", "Identifier_Linkage", "Universal sample ID never permitted in X", "No", "Sample ID;sample_id"),
        ("OTHER_PATIENT_ID", "HARD_BLOCKED_IDENTIFIER", "Identifier_Linkage", "GDC UUID never permitted in X", "No", "other_patient_id"),
        ("GEO_GSM", "HARD_BLOCKED_IDENTIFIER", "Identifier_Linkage", "GEO GSM accession never permitted in X", "No", "geo_gsm"),
        ("SAMPLE_TITLE", "HARD_BLOCKED_IDENTIFIER", "Identifier_Linkage", "Sample title never permitted in X", "No", "sample_title"),
        ("scan-b external id", "HARD_BLOCKED_IDENTIFIER", "Identifier_Linkage", "SCAN-B external ID never permitted in X", "No", "scan_b_external_id"),
        ("COHORT", "HARD_BLOCKED_IDENTIFIER_OR_ADMIN", "Site_Batch_Artifact", "Site/cohort wave proxy never permitted in X", "No", "Cohort"),
        ("RFS_MONTHS", "HARD_BLOCKED_TARGET", "Primary_Survival_Duration_Y", "Primary RFS duration target T", "No", "Relapse Free Status (Months);relapse_free_status_months"),
        ("RFS_STATUS", "HARD_BLOCKED_TARGET", "Primary_Survival_Event_Y", "Primary RFS event target E", "No", "Relapse Free Status;relapse_free_status"),
        ("OS_MONTHS", "HARD_BLOCKED_TARGET", "Secondary_Competing_Outcome_Y", "OS duration target", "No", "Overall Survival (Months);overall_survival_months;overall survival days"),
        ("OS_STATUS", "HARD_BLOCKED_TARGET", "Secondary_Competing_Outcome_Y", "OS event target", "No", "Overall Survival Status;overall_survival_status;overall survival event"),
        ("VITAL_STATUS", "HARD_BLOCKED_TARGET", "Vital_CauseOfDeath_Outcome_Y", "Vital status / competing risk outcome", "No", "Patient's Vital Status;patients_vital_status;Death from Cancer;death_from_cancer"),
        ("PFS_MONTHS", "HARD_BLOCKED_TARGET", "Primary_Survival_Duration_Y", "TCGA PFI/PFS duration target", "No", "pfs_months"),
        ("PFS_STATUS", "HARD_BLOCKED_TARGET", "Primary_Survival_Event_Y", "TCGA PFI/PFS event target", "No", "pfs_status"),
        ("DFS_MONTHS", "HARD_BLOCKED_TARGET", "Primary_Survival_Duration_Y", "TCGA DFS duration target", "No", "dfs_months"),
        ("DFS_STATUS", "HARD_BLOCKED_TARGET", "Primary_Survival_Event_Y", "TCGA DFS event target", "No", "dfs_status"),
        ("DSS_MONTHS", "HARD_BLOCKED_TARGET", "Secondary_Competing_Outcome_Y", "TCGA DSS duration target", "No", "dss_months"),
        ("DSS_STATUS", "HARD_BLOCKED_TARGET", "Secondary_Competing_Outcome_Y", "TCGA DSS event target", "No", "dss_status"),
        ("DAYS_LAST_FOLLOWUP", "HARD_BLOCKED_POST_BASELINE_PROXY", "PostBaseline_FollowUp_Outcome_Leak", "Direct survival follow-up proxy", "No", "days_last_followup"),
        ("NEW_TUMOR_EVENT_AFTER_INITIAL_TREATMENT", "HARD_BLOCKED_POST_BASELINE_PROXY", "PostBaseline_FollowUp_Outcome_Leak", "Post-baseline recurrence leak", "No", "new_tumor_event_after_initial_treatment"),
        ("PERSON_NEOPLASM_CANCER_STATUS", "HARD_BLOCKED_POST_BASELINE_PROXY", "PostBaseline_FollowUp_Outcome_Leak", "Post-baseline tumor status leak", "No", "person_neoplasm_cancer_status"),
        ("FORM_COMPLETION_DATE", "HARD_BLOCKED_IDENTIFIER_OR_ADMIN", "Temporal_Abstraction_Date", "Form completion date correlates w/ follow-up era", "No", "form_completion_date"),
        ("CHEMOTHERAPY", "CONDITIONAL_TREATMENT_CONFOUNDER", "Adjuvant_Or_Neoadjuvant_Confounding", "Excluded from baseline X_primary by default (UD04)", "Yes_High_AdjuvantConfound", "Chemotherapy;chemo treated"),
        ("HORMONE_THERAPY", "CONDITIONAL_TREATMENT_CONFOUNDER", "Adjuvant_Or_Neoadjuvant_Confounding", "Excluded from baseline X_primary by default (UD04)", "Yes_High_AdjuvantConfound", "Hormone Therapy;endocrine treated"),
        ("RADIO_THERAPY", "CONDITIONAL_TREATMENT_CONFOUNDER", "Adjuvant_Or_Neoadjuvant_Confounding", "Excluded from baseline X_primary by default (UD04)", "Yes_High_AdjuvantConfound", "Radio Therapy;RADIATION_THERAPY"),
        ("BREAST_SURGERY", "CONDITIONAL_TREATMENT_CONFOUNDER", "Adjuvant_Or_Neoadjuvant_Confounding", "Surgical procedure excluded from baseline X_primary by default (UD04)", "Yes_Moderate_SurgicalConfound", "Type of Breast Surgery"),
    ]
    for name, disp, cat, note, tx, aliases in universal_rules:
        fw_rows.append([f"FW{fwid:04d}", "ALL", name, disp, cat, note, tx, aliases, "exact_or_normalized_alias"])
        fwid += 1

    with (root / "04_Features_Endpoints/features.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(feat_header)
        w.writerows(feat_rows)

    fw_header = [
        "FirewallID", "DatasetID", "ColumnName", "Disposition", "LeakageCategory",
        "Rationale", "TreatmentPolicyRole", "NormalizedAliases", "DetectionPattern",
    ]
    with (root / "04_Features_Endpoints/leakage_firewall.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(fw_header)
        w.writerows(fw_rows)

    return len(feat_rows), len(fw_rows)


if __name__ == "__main__":
    n_feat, n_fw = build()
    print(f"[OK] Built features.csv ({n_feat} rows) and leakage_firewall.csv ({n_fw} rules).")
