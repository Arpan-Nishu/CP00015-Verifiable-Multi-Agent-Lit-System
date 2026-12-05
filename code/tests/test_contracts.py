"""Deterministic contract and verification tests for CP00015."""

import json
from pathlib import Path
import sys

import jsonschema
from pydantic import ValidationError
import pytest

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS_DIR = ROOT / "contracts" / "v1.0"
sys.path.insert(0, str(CONTRACTS_DIR))

from interfaces import (  # noqa: E402
    ExtractedRow,
    PassageChunk,
    VerificationVerdict,
    apply_verifier_gate,
    compute_record_hash,
    make_mock_pipeline_fixture,
)


def _load_schema() -> dict:
    return json.loads((CONTRACTS_DIR / "schema_v1.json").read_text(encoding="utf-8"))


def test_schema_v1_validates_mock_supported_row() -> None:
    schema = _load_schema()
    _, rows, _ = make_mock_pipeline_fixture()
    payload = rows[0].model_dump(mode="json")
    payload["char_span"] = list(payload["char_span"])
    jsonschema.validate(instance=payload, schema=schema)


def test_schema_rejects_illegal_dose_unit() -> None:
    schema = _load_schema()
    _, rows, _ = make_mock_pipeline_fixture()
    bad_payload = rows[0].model_dump(mode="json")
    bad_payload["char_span"] = list(bad_payload["char_span"])
    bad_payload["dose_unit"] = "pill_per_day"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=bad_payload, schema=schema)
    with pytest.raises(ValidationError):
        ExtractedRow(**bad_payload)


def test_not_stated_and_not_applicable_require_null_dose() -> None:
    for unit_val in ("not_stated", "not_applicable"):
        with pytest.raises(ValidationError):
            ExtractedRow(
                row_id="R_BAD",
                paper_id="P1",
                compound="CompX",
                plant_source="PlantY",
                molecular_target="JAK1",
                assay_type="in_silico",
                outcome="docked",
                dose_value=5.0,
                dose_unit=unit_val,
                citation_id="P1",
                source_sentence="Mock docking passage.",
                char_span=(0, 21),
            )
        row = ExtractedRow(
            row_id="R_OK",
            paper_id="P1",
            compound="CompX",
            plant_source="PlantY",
            molecular_target="JAK1",
            assay_type="in_silico",
            outcome="docked",
            dose_value=None,
            dose_unit=unit_val,
            citation_id="P1",
            source_sentence="Mock docking passage.",
            char_span=(0, 21),
        )
        assert row.dose_value is None


def test_physical_dose_unit_rejects_missing_dose_value() -> None:
    with pytest.raises(ValidationError):
        ExtractedRow(
            row_id="R_MISSING_DOSE",
            paper_id="P1",
            compound="CompX",
            plant_source="PlantY",
            molecular_target="JAK1",
            assay_type="in_vitro",
            outcome="inhibited",
            dose_value=None,
            dose_unit="uM",
            citation_id="P1",
            source_sentence="CompX inhibited JAK1.",
            char_span=(0, 20),
        )


def test_passage_chunk_span_guard() -> None:
    with pytest.raises(ValidationError):
        PassageChunk(
            chunk_id="C1",
            paper_id="P1",
            section="Results",
            text="Valid text.",
            char_start=10,
            char_end=10,
        )


def test_verifier_gate_deletes_contradicted_and_unsupported_rows() -> None:
    _, rows, verdicts = make_mock_pipeline_fixture()
    unsupported_row = rows[0].model_copy(update={"row_id": "MOCK_ROW_UNSUPPORTED"})
    verdicts_ext = list(verdicts) + [
        VerificationVerdict(
            row_id="MOCK_ROW_UNSUPPORTED",
            field_name="compound",
            label="UNSUPPORTED",
            confidence=0.95,
            rationale="Compound omitted from sentence.",
        )
    ]
    kept, deleted = apply_verifier_gate([rows[0], rows[1], unsupported_row], verdicts_ext)
    assert len(kept) == 1
    assert kept[0].verified_row.row_id == "MOCK_ROW_SUPPORTED"
    deleted_ids = {item["row_id"] for item in deleted}
    assert deleted_ids == {"MOCK_ROW_FABRICATED_DOSE", "MOCK_ROW_UNSUPPORTED"}


def test_verifier_gate_deletes_missing_field_verdicts() -> None:
    _, rows, verdicts = make_mock_pipeline_fixture()
    partial = [v for v in verdicts if not (v.row_id == rows[0].row_id and v.field_name == "citation_id")]
    kept, deleted = apply_verifier_gate([rows[0]], partial)
    assert kept == []
    assert "citation_id:MISSING_VERDICT" in deleted[0]["reasons"]


def test_sha256_record_hash_is_deterministic() -> None:
    _, rows, verdicts = make_mock_pipeline_fixture()
    sup_verdicts = [v for v in verdicts if v.row_id == rows[0].row_id]
    h1 = compute_record_hash(rows[0], sup_verdicts)
    h2 = compute_record_hash(rows[0], list(reversed(sup_verdicts)))
    assert len(h1) == 64 and h1 == h2


def test_pilot_gold_template_complies_with_schema() -> None:
    schema = _load_schema()
    pilot_file = CONTRACTS_DIR / "pilot_gold_template.jsonl"
    lines = [ln for ln in pilot_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) >= 1
    for ln in lines:
        rec = json.loads(ln)
        jsonschema.validate(instance=rec, schema=schema)
        ExtractedRow(**rec)
