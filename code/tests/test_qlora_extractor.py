"""Personalized starter unit tests for Shreya Chhabra (Track B1: Constrained QLoRA Extraction Lead)."""

from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

from qlora_extractor import run_track_step  # noqa: E402


def test_qlora_extractor_returns_zero_fabrication_baseline() -> None:
    out = run_track_step({"phase": "I"})
    assert out["cohort"] == "CP00015"
    assert out["student"] == "Shreya Chhabra"
    assert out["roll_no"] == "23035010282"
    assert out["survivors"] == 1
    assert out["deleted"] >= 1
    assert out["custom_payload_keys"] == ["phase"]
