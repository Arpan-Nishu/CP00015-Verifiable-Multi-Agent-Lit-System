"""Track implementation module (reranker_ablation) for IITG OES Capstone CP00015.

Maintainer: Ankur (23035010351, ankur0351@op.iitg.ac.in)
Track: Track A2-II: Reranking & Retrieval Ablation Lead (Objective-2 Entry)
Branch: track-a2-obj2-ankur
Non-Overlap Boundary: Consumes top-K candidate PassageChunk pools from Track A2-I (Sandeep, hybrid_retriever.py)
or locked JSONL fixtures and executes biomedical synonym expansion, pairwise Cross-Encoder scoring,
and chunk-overlap sensitivity ablations.
"""

import math
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Sequence

CONTRACTS_DIR = Path(__file__).resolve().parents[1] / "contracts" / "v1.0"
if str(CONTRACTS_DIR) not in sys.path:
    sys.path.insert(0, str(CONTRACTS_DIR))

from interfaces import (  # noqa: E402
    PassageChunk,
    apply_verifier_gate,
    make_mock_pipeline_fixture,
)

RA_SYNONYM_LEXICON: Dict[str, List[str]] = {
    "jak1": ["janus kinase 1", "jak1/stat3", "stat3"],
    "stat3": ["signal transducer and activator of transcription 3", "jak1/stat3"],
    "nf-kappab": ["nuclear factor kappa-b", "nf-kb", "p65"],
    "cox-2": ["cyclooxygenase-2", "ptgs2", "prostaglandin"],
    "5-lox": ["5-lipoxygenase", "alox5", "leukotriene"],
    "ic50": ["half-maximal inhibitory concentration", "uM", "nM", "inhibited"],
}

DOSE_PATTERN = re.compile(r"\b\d+(?:\.\d+)?\s*(?:nM|uM|mM|ug/mL|mg/kg)\b", flags=re.IGNORECASE)


def expand_biomedical_query(query: str) -> List[str]:
    """Expand an RA query deterministically using curated target and assay synonyms."""
    tokens = [t.strip(".,;:()[]").lower() for t in query.split() if t.strip()]
    expanded: List[str] = list(tokens)
    for tok in tokens:
        for syn in RA_SYNONYM_LEXICON.get(tok, []):
            if syn not in expanded:
                expanded.append(syn)
    return expanded


def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(min(x, 30.0), -30.0)))


def rerank_candidates(
    query: str,
    candidates: Sequence[PassageChunk],
    top_k: int = 5,
) -> List[Dict[str, Any]]:
    """Score (query, PassageChunk) pairs jointly and return top_k sorted results."""
    expanded_terms = expand_biomedical_query(query)
    raw_terms = [t.strip(".,;:()[]").lower() for t in query.split() if len(t.strip()) >= 2]

    scored: List[Dict[str, Any]] = []
    for idx, chunk in enumerate(candidates):
        low = chunk.text.lower()
        exact_hits = sum(1 for t in raw_terms if t in low)
        syn_hits = sum(1 for t in expanded_terms if t in low)
        has_dose = 1.0 if DOSE_PATTERN.search(chunk.text) else 0.0
        sec_bonus = 0.6 if chunk.section.lower() in ("results", "methods", "pharmacology") else 0.0
        prior_rank_decay = 1.0 / (60.0 + idx + 1.0)
        logit = -1.2 + 0.85 * exact_hits + 0.35 * syn_hits + 0.90 * has_dose + sec_bonus + prior_rank_decay
        scored.append(
            {
                "chunk": chunk,
                "rerank_score": round(_sigmoid(logit), 6),
                "exact_term_hits": exact_hits,
                "dose_anchored": bool(has_dose),
            }
        )

    scored.sort(key=lambda item: (-item["rerank_score"], item["chunk"].chunk_id))
    return scored[: max(1, top_k)]


def run_track_step(payload: Dict[str, Any] = None) -> Dict[str, Any]:
    """Execute deterministic Week-1 Objective-2 starter check for Ankur (CP00015 Track A2-II)."""
    chunk, rows, verdicts = make_mock_pipeline_fixture()
    survivors, deleted = apply_verifier_gate(rows, verdicts)
    ranked = rerank_candidates("Compound Alpha Target Gamma 10 uM", [chunk], top_k=1)
    return {
        "cohort": "CP00015",
        "student": "Ankur",
        "roll_no": "23035010351",
        "track": "Track A2-II: Reranking & Retrieval Ablation Lead (Obj-2 Entry)",
        "entry_objective": 2,
        "module": "reranker_ablation",
        "sample_chunk_id": chunk.chunk_id,
        "top_rerank_score": ranked[0]["rerank_score"],
        "survivor_audit_hash": survivors[0].audit_hash_sha256 if survivors else "",
        "input_rows": len(rows),
        "survivors": len(survivors),
        "deleted": len(deleted),
        "custom_payload_keys": sorted((payload or {}).keys()),
    }


if __name__ == "__main__":
    print(run_track_step())
