"""Track implementation starter module (audit_ui_kappa) for IITG OES Capstone CP00015.

Maintainer: Shivanya Rathaur (23035010418, r.shivanya@op.iitg.ac.in)
Track: Track D3: Audit UI & Agreement Lead
Branch: track-d3-shivanya
"""

from pathlib import Path
import sys
from typing import Any, Dict, List

CONTRACTS_DIR = Path(__file__).resolve().parents[1] / "contracts" / "v1.0"
if str(CONTRACTS_DIR) not in sys.path:
    sys.path.insert(0, str(CONTRACTS_DIR))

from interfaces import (  # noqa: E402
    ExtractedRow,
    PassageChunk,
    VerificationVerdict,
    apply_verifier_gate,
    compute_record_hash,
    make_mock_pipeline_fixture,
)


def run_track_step(payload: Dict[str, Any] = None) -> Dict[str, Any]:
    """Execute deterministic Week-1 starter pipeline check for Track D3: Audit UI & Agreement Lead."""
    chunk, rows, verdicts = make_mock_pipeline_fixture()
    survivors, deleted = apply_verifier_gate(rows, verdicts)
    return {
        "cohort": "CP00015",
        "student": "Shivanya Rathaur",
        "roll_no": "23035010418",
        "track": "Track D3: Audit UI & Agreement Lead",
        "module": "audit_ui_kappa",
        "sample_chunk_id": chunk.chunk_id,
        "sample_chunk_chars": len(chunk.text),
        "survivor_audit_hash": survivors[0].audit_hash_sha256 if survivors else "",
        "input_rows": len(rows),
        "survivors": len(survivors),
        "deleted": len(deleted),
        "custom_payload_keys": sorted((payload or {}).keys()),
    }


if __name__ == "__main__":
    print(run_track_step())
