"""Personalized starter unit tests for Vineet Kumar (Track B2: Extraction QA & Unit Normalizer)."""

from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

from si_unit_normalizer import run_track_step  # noqa: E402


def test_si_unit_normalizer_returns_zero_fabrication_baseline() -> None:
    out = run_track_step({"phase": "I"})
    assert out["cohort"] == "CP00015"
    assert out["roll_no"] == "23035010416"
    assert out["survivors"] == 1
    assert out["deleted"] >= 1
    assert out["custom_payload_keys"] == ["phase"]
