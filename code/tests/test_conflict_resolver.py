"""Unit tests for Nitin Kushwah (23035010381) — CP00015 Track D1-II (Objective-2 Entry: Cross-Study Conflict Resolver)."""

from pathlib import Path
import sys

CODE_ROOT = Path(__file__).resolve().parents[1]
CONTRACTS_DIR = CODE_ROOT / "contracts" / "v1.0"
for p in (CODE_ROOT, CONTRACTS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from interfaces import EvidenceRecord, ExtractedRow, REQUIRED_VERIFIED_FIELDS, VerificationVerdict, compute_record_hash  # noqa: E402
from src.conflict_resolver import detect_cross_study_conflicts, normalize_dose_to_micromolar, run_track_step  # noqa: E402


def _make_record(row_id: str, paper_id: str, outcome: str, dose_val: float, dose_unit: str = "uM") -> EvidenceRecord:
    sent = f"Study {paper_id}: Resveratrol {outcome} NF-kappaB at {dose_val} {dose_unit}."
    row = ExtractedRow(
        row_id=row_id,
        paper_id=paper_id,
        compound="Resveratrol",
        plant_source="Vitis vinifera",
        molecular_target="NF-kappaB",
        assay_type="in_vitro",
        outcome=outcome,
        dose_value=dose_val,
        dose_unit=dose_unit,
        citation_id=paper_id,
        source_sentence=sent,
        char_span=(0, len(sent)),
    )
    verdicts = [
        VerificationVerdict(
            row_id=row_id,
            field_name=f,
            label="SUPPORTED",
            confidence=0.98,
            rationale="Exact sentence match",
        )
        for f in REQUIRED_VERIFIED_FIELDS
    ]
    return EvidenceRecord(
        verified_row=row,
        conflict_flags=[],
        audit_hash_sha256=compute_record_hash(row, verdicts),
    )


def test_conflict_resolver_track_identity():
    out = run_track_step({"dose_ratio_threshold": 10.0})
    assert out["cohort"] == "CP00015"
    assert out["student"] == "Nitin Kushwah"
    assert out["roll_no"] == "23035010381"
    assert out["entry_objective"] == 2
    assert out["module"] == "conflict_resolver"


def test_detect_cross_study_conflicts_flags_polarity_and_dose_spread():
    assert abs(normalize_dose_to_micromolar(0.5, "mM") - 500.0) < 1e-6
    r1 = _make_record("R1", "PMC101", "inhibited phosphorylation", 5.0, "uM")
    r2 = _make_record("R2", "PMC202", "no inhibition observed", 0.25, "mM")
    resolved, summary = detect_cross_study_conflicts([r1, r2], dose_ratio_threshold=10.0)
    assert summary["conflict_pair_count"] >= 1
    all_flags = set(resolved[0].conflict_flags) | set(resolved[1].conflict_flags)
    assert "OUTCOME_POLARITY_CONFLICT" in all_flags
    assert "DOSE_SPREAD_GT_10X" in all_flags
