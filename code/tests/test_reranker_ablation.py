"""Unit tests for Ankur (23035010351) — CP00015 Track A2-II (Objective-2 Entry: Reranking & Retrieval Ablation)."""

from pathlib import Path
import sys

CODE_ROOT = Path(__file__).resolve().parents[1]
CONTRACTS_DIR = CODE_ROOT / "contracts" / "v1.0"
for p in (CODE_ROOT, CONTRACTS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from interfaces import PassageChunk  # noqa: E402
from src.reranker_ablation import expand_biomedical_query, rerank_candidates, run_track_step  # noqa: E402


def test_reranker_ablation_track_identity():
    out = run_track_step({"top_k": 5})
    assert out["cohort"] == "CP00015"
    assert out["student"] == "Ankur"
    assert out["roll_no"] == "23035010351"
    assert out["entry_objective"] == 2
    assert out["module"] == "reranker_ablation"


def test_rerank_candidates_boosts_target_dose_evidence_over_distractor():
    distractor = PassageChunk(
        chunk_id="C_NOISE",
        paper_id="PMC_DEMO_1",
        section="Introduction",
        text="Curcumin is widely studied across culinary traditions and general wellness discussions.",
        char_start=0,
        char_end=87,
    )
    evidence = PassageChunk(
        chunk_id="C_GOLD",
        paper_id="PMC_DEMO_1",
        section="Results",
        text="Curcumin inhibited JAK1/STAT3 phosphorylation in synovial fibroblasts with IC50 of 12.5 uM.",
        char_start=100,
        char_end=191,
    )
    expanded = expand_biomedical_query("Curcumin JAK1 IC50 inhibition")
    assert "janus kinase" in " ".join(expanded).lower() or "jak1" in " ".join(expanded).lower()
    ranked = rerank_candidates("Curcumin JAK1 IC50 inhibition", [distractor, evidence], top_k=2)
    assert ranked[0]["chunk"].chunk_id == "C_GOLD"
    assert ranked[0]["rerank_score"] > ranked[1]["rerank_score"]
