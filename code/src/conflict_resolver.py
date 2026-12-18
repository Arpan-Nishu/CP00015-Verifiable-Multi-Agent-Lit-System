"""Track implementation module (conflict_resolver) for IITG OES Capstone CP00015.

Maintainer: Nitin Kushwah (23035010381, n.kushwah@op.iitg.ac.in)
Track: Track D1-II: Cross-Study Conflict & Discrepancy Lead (Objective-2 Entry)
Branch: track-d1-obj2-nitin
Non-Overlap Boundary: Consumes verified EvidenceRecord survivor tuples from Track D1-I (Sagar Pundir,
evidence_synthesizer.py) or JSONL fixtures, detects outcome polarity contradictions and >= 10x molar
dose-spread discrepancies within stratified assay regimes, and populates conflict_flags transparently.
"""

import math
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

CONTRACTS_DIR = Path(__file__).resolve().parents[1] / "contracts" / "v1.0"
if str(CONTRACTS_DIR) not in sys.path:
    sys.path.insert(0, str(CONTRACTS_DIR))

from interfaces import (  # noqa: E402
    EvidenceRecord,
    apply_verifier_gate,
    make_mock_pipeline_fixture,
)

MOLAR_TO_UM: Dict[str, float] = {
    "nM": 1e-3,
    "uM": 1.0,
    "mM": 1e3,
}

NEGATIVE_MARKERS = ("no inhibition", "inactive", "failed to inhibit", "no significant effect", "did not inhibit", "activated")
POSITIVE_MARKERS = ("inhibited", "suppressed", "downregulated", "attenuated", "reduced", "blocked")


def normalize_dose_to_micromolar(dose_value: Optional[float], dose_unit: str) -> Optional[float]:
    """Convert molar concentration units (nM, uM, mM) to canonical micromolar (uM) scale."""
    if dose_value is None or dose_value <= 0.0:
        return None
    factor = MOLAR_TO_UM.get(dose_unit)
    if factor is None:
        return None
    return float(dose_value) * factor


def classify_outcome_polarity(outcome_text: str) -> int:
    """Return +1 for inhibitory/therapeutic effect, -1 for null/opposing effect, 0 if neutral."""
    low = outcome_text.lower()
    for marker in NEGATIVE_MARKERS:
        if marker in low:
            return -1
    for marker in POSITIVE_MARKERS:
        if marker in low:
            return 1
    return 0


def detect_cross_study_conflicts(
    records: Sequence[EvidenceRecord],
    dose_ratio_threshold: float = 10.0,
) -> Tuple[List[EvidenceRecord], Dict[str, Any]]:
    """Annotate surviving EvidenceRecord tuples with cross-study polarity and dose-spread flags."""
    groups: Dict[Tuple[str, str, str], List[int]] = {}
    for idx, rec in enumerate(records):
        r = rec.verified_row
        key = (r.compound.strip().lower(), r.molecular_target.strip().lower(), r.assay_type)
        groups.setdefault(key, []).append(idx)

    flags_by_idx: Dict[int, List[str]] = {i: list(records[i].conflict_flags) for i in range(len(records))}
    conflict_groups = 0
    log10_cutoff = math.log10(max(dose_ratio_threshold, 1.0001))

    for key, idxs in groups.items():
        distinct_papers = {records[i].verified_row.paper_id for i in idxs}
        if len(distinct_papers) < 2:
            continue

        polarities = {classify_outcome_polarity(records[i].verified_row.outcome) for i in idxs}
        has_polarity_conflict = (1 in polarities) and (-1 in polarities)

        um_doses = [
            d
            for i in idxs
            for d in [normalize_dose_to_micromolar(records[i].verified_row.dose_value, records[i].verified_row.dose_unit)]
            if d is not None
        ]
        log_spread = math.log10(max(um_doses) / min(um_doses)) if len(um_doses) >= 2 and min(um_doses) > 0 else 0.0
        has_dose_conflict = log_spread >= log10_cutoff

        if has_polarity_conflict or has_dose_conflict:
            conflict_groups += 1
            for i in idxs:
                if has_polarity_conflict and "OUTCOME_POLARITY_CONFLICT" not in flags_by_idx[i]:
                    flags_by_idx[i].append("OUTCOME_POLARITY_CONFLICT")
                if has_dose_conflict and "DOSE_SPREAD_GT_10X" not in flags_by_idx[i]:
                    flags_by_idx[i].append("DOSE_SPREAD_GT_10X")

    updated = [
        EvidenceRecord(
            verified_row=rec.verified_row,
            conflict_flags=sorted(flags_by_idx[idx]),
            audit_hash_sha256=rec.audit_hash_sha256,
        )
        for idx, rec in enumerate(records)
    ]
    return updated, {
        "total_records": len(records),
        "evaluated_groups": len(groups),
        "conflict_pair_count": conflict_groups,
    }


def run_track_step(payload: Dict[str, Any] = None) -> Dict[str, Any]:
    """Execute deterministic Week-1 Objective-2 starter check for Nitin Kushwah (CP00015 Track D1-II)."""
    chunk, rows, verdicts = make_mock_pipeline_fixture()
    survivors, deleted = apply_verifier_gate(rows, verdicts)
    threshold = float((payload or {}).get("dose_ratio_threshold", 10.0))
    resolved, summary = detect_cross_study_conflicts(survivors, dose_ratio_threshold=threshold)
    return {
        "cohort": "CP00015",
        "student": "Nitin Kushwah",
        "roll_no": "23035010381",
        "track": "Track D1-II: Cross-Study Conflict & Discrepancy Lead (Obj-2 Entry)",
        "entry_objective": 2,
        "module": "conflict_resolver",
        "sample_chunk_id": chunk.chunk_id,
        "survivor_audit_hash": resolved[0].audit_hash_sha256 if resolved else "",
        "input_rows": len(rows),
        "survivors": len(resolved),
        "deleted": len(deleted),
        "conflict_pair_count": summary["conflict_pair_count"],
        "custom_payload_keys": sorted((payload or {}).keys()),
    }


if __name__ == "__main__":
    print(run_track_step())
