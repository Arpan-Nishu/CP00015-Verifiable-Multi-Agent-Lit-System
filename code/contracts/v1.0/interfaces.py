"""Canonical Pydantic v2 inter-agent contracts and hard-deletion gate for CP00015.

Maintainer: IIT Guwahati OES Capstone Cohort CP00015 (Mentor: Arpan Nishu).
"""

from hashlib import sha256
import json
from typing import Dict, List, Literal, Optional, Tuple

try:
    from pydantic import BaseModel, Field, model_validator
except ImportError as exc:  # pragma: no cover
    raise ImportError("CP00015 contracts require pydantic>=2.0") from exc


DoseUnit = Literal["nM", "uM", "mM", "mg/kg", "ug/mL", "not_stated", "not_applicable"]
AssayType = Literal["in_vitro", "in_vivo", "in_silico", "ex_vivo", "clinical_observational", "not_stated"]
VerdictLabel = Literal["SUPPORTED", "CONTRADICTED", "UNSUPPORTED"]


class PassageChunk(BaseModel):
    """Section-aware document chunk emitted by Track A (Retriever)."""

    chunk_id: str = Field(..., min_length=1)
    paper_id: str = Field(..., min_length=1)
    section: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)
    char_start: int = Field(..., ge=0)
    char_end: int = Field(..., gt=0)

    @model_validator(mode="after")
    def _check_span(self) -> "PassageChunk":
        if self.char_end <= self.char_start:
            raise ValueError("char_end must be strictly greater than char_start")
        return self


class ExtractedRow(BaseModel):
    """Schema-constrained scientific claim row emitted by Track B (Extractor)."""

    row_id: str = Field(..., min_length=1)
    paper_id: str = Field(..., min_length=1)
    compound: str = Field(..., min_length=1)
    plant_source: str = Field(..., min_length=1)
    molecular_target: str = Field(..., min_length=1)
    assay_type: AssayType
    outcome: str = Field(..., min_length=1)
    dose_value: Optional[float] = Field(default=None, ge=0.0)
    dose_unit: DoseUnit
    citation_id: str = Field(..., min_length=1)
    source_sentence: str = Field(..., min_length=1)
    char_span: Tuple[int, int]

    @model_validator(mode="after")
    def _check_null_and_span(self) -> "ExtractedRow":
        start, end = self.char_span
        if start < 0 or end <= start:
            raise ValueError("char_span must satisfy 0 <= start < end")
        if self.dose_unit in ("not_stated", "not_applicable") and self.dose_value is not None:
            raise ValueError("dose_value must be None when dose_unit is not_stated/not_applicable")
        if self.dose_unit not in ("not_stated", "not_applicable") and self.dose_value is None:
            raise ValueError("dose_value is required whenever a physical dose_unit is specified")
        return self


class VerificationVerdict(BaseModel):
    """Field-level verdict emitted by Track C (Context-Isolated Verifier)."""

    row_id: str = Field(..., min_length=1)
    field_name: str = Field(..., min_length=1)
    label: VerdictLabel
    confidence: float = Field(..., ge=0.0, le=1.0)
    rationale: str = Field(..., min_length=1)


class EvidenceRecord(BaseModel):
    """Immutable survivor record emitted by Track D (Synthesizer)."""

    verified_row: ExtractedRow
    conflict_flags: List[str] = Field(default_factory=list)
    audit_hash_sha256: str = Field(..., min_length=64, max_length=64)


REQUIRED_VERIFIED_FIELDS = (
    "compound",
    "plant_source",
    "molecular_target",
    "assay_type",
    "outcome",
    "dose_value",
    "citation_id",
)


def compute_record_hash(row: ExtractedRow, verdicts: List[VerificationVerdict]) -> str:
    """Return deterministic SHA-256 provenance digest for an EvidenceRecord."""
    payload = {
        "row": row.model_dump(mode="json"),
        "verdicts": [v.model_dump(mode="json") for v in sorted(verdicts, key=lambda x: x.field_name)],
    }
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=True).encode("utf-8")
    return sha256(encoded).hexdigest()


def apply_verifier_gate(
    rows: List[ExtractedRow],
    verdicts: List[VerificationVerdict],
) -> Tuple[List[EvidenceRecord], List[Dict[str, str]]]:
    """Purge any row having a CONTRADICTED, UNSUPPORTED, or missing field verdict.

    Returns (survivors, deletion_log) with target 0.0% ungrounded survivor rate.
    """
    by_row: Dict[str, Dict[str, VerificationVerdict]] = {}
    for verdict in verdicts:
        by_row.setdefault(verdict.row_id, {})[verdict.field_name] = verdict

    survivors: List[EvidenceRecord] = []
    deleted: List[Dict[str, str]] = []

    for row in rows:
        row_verdicts = by_row.get(row.row_id, {})
        failed_reasons: List[str] = []
        for field in REQUIRED_VERIFIED_FIELDS:
            verdict = row_verdicts.get(field)
            if verdict is None:
                failed_reasons.append(f"{field}:MISSING_VERDICT")
            elif verdict.label != "SUPPORTED":
                failed_reasons.append(f"{field}:{verdict.label}")

        if failed_reasons:
            deleted.append({"row_id": row.row_id, "reasons": "; ".join(failed_reasons)})
            continue

        ordered_verdicts = [row_verdicts[f] for f in REQUIRED_VERIFIED_FIELDS]
        survivors.append(
            EvidenceRecord(
                verified_row=row,
                conflict_flags=[],
                audit_hash_sha256=compute_record_hash(row, ordered_verdicts),
            )
        )

    return survivors, deleted


def make_mock_pipeline_fixture() -> Tuple[PassageChunk, List[ExtractedRow], List[VerificationVerdict]]:
    """Build deterministic mock objects for Day-2 independent track CI testing."""
    sentence = "Synthetic mock passage: Compound Alpha from Plant Beta inhibited Target Gamma at 10 uM."
    chunk = PassageChunk(
        chunk_id="MOCK_CHUNK_001",
        paper_id="TEMPLATE_EXAMPLE_DO_NOT_USE_FOR_TRAINING",
        section="Results",
        text=sentence,
        char_start=0,
        char_end=len(sentence),
    )
    row_supported = ExtractedRow(
        row_id="MOCK_ROW_SUPPORTED",
        paper_id=chunk.paper_id,
        compound="Compound Alpha",
        plant_source="Plant Beta",
        molecular_target="Target Gamma",
        assay_type="in_vitro",
        outcome="inhibited Target Gamma",
        dose_value=10.0,
        dose_unit="uM",
        citation_id=chunk.paper_id,
        source_sentence=sentence,
        char_span=(0, len(sentence)),
    )
    row_fabricated_dose = row_supported.model_copy(
        update={"row_id": "MOCK_ROW_FABRICATED_DOSE", "dose_value": 999.0}
    )

    verdicts: List[VerificationVerdict] = []
    for field in REQUIRED_VERIFIED_FIELDS:
        verdicts.append(
            VerificationVerdict(
                row_id=row_supported.row_id,
                field_name=field,
                label="SUPPORTED",
                confidence=0.99,
                rationale="Mock verbatim match.",
            )
        )
        verdicts.append(
            VerificationVerdict(
                row_id=row_fabricated_dose.row_id,
                field_name=field,
                label="CONTRADICTED" if field == "dose_value" else "SUPPORTED",
                confidence=0.99,
                rationale="Dose 999.0 contradicts mock source 10 uM." if field == "dose_value" else "Match.",
            )
        )
    return chunk, [row_supported, row_fabricated_dose], verdicts


if __name__ == "__main__":
    _, mock_rows, mock_verdicts = make_mock_pipeline_fixture()
    kept, purged = apply_verifier_gate(mock_rows, mock_verdicts)
    assert len(kept) == 1 and kept[0].verified_row.row_id == "MOCK_ROW_SUPPORTED"
    assert len(purged) == 1 and purged[0]["row_id"] == "MOCK_ROW_FABRICATED_DOSE"
    print(f"CP00015 interfaces self-test PASS: kept={len(kept)} purged={len(purged)} (0% fabrication survivor)")
