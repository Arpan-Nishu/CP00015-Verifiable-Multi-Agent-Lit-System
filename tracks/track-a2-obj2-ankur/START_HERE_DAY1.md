# Day-1 Quickstart & Access Card — Ankur (`23035010351`)

**Cohort:** `CP00015` | **Track:** **Track A2-II: Reranking & Retrieval Ablation Lead (Obj-2 Entry)** | **Entry Stream:** Objective `2`  
**Git Branch:** `track-a2-obj2-ankur` (plus `track-a2-obj2-ankur-obj1`, `track-a2-obj2-ankur-obj2`, `track-a2-obj2-ankur-obj3`) | **Owned Module:** `code/src/reranker_ablation.py`  
**Primary Exit Benchmark:** `Rerank Recall@5 >= 0.91` — Cross-Encoder Reranking Gain & Mean Reciprocal Rank (*Nogueira & Cho (2019), arXiv:1901.04085; Manning et al. (2008)*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

> **Formal Written Confirmation of Revised Allocation:** Formally allocated to CP00015 Track A2-II (Objective-2 Entry: Cross-Encoder Reranking & Retrieval Ablation Lead) under Mentor Arpan Nishu to prevent retrieval overlap while completing the full 36-credit Phases I--III progression.

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_A2_II_Ankur_23035010351_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_A2_II_Ankur_23035010351_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/reranker_ablation.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-a2-obj2-ankur
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Starts directly from Track A2 Objective 2 (reranker_ablation.py: Biomedical Query Expansion, Pairwise Cross-Encoder Neural Reranking, and Chunk-Overlap Sensitivity Ablations) consuming top-20 candidate fixtures so there is 0% code or task overlap with Sandeep (Track A2-I).
- Commit only inside `code/src/reranker_ablation.py`, `code/tests/test_reranker_ablation.py`, and `tracks/track-a2-obj2-ankur/`.
- Bring your updated `slides/CP00015_Track_A2_II_Ankur_23035010351_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
