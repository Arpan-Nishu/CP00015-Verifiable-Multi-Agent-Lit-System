# Day-1 Quickstart & Access Card — Sandeep (`23035010248`)

**Cohort:** `CP00015` | **Track:** **Track A2-I: Hybrid Retrieval Lead** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-a2-sandeep` (plus `track-a2-sandeep-obj1`, `track-a2-sandeep-obj2`, `track-a2-sandeep-obj3`) | **Owned Module:** `code/src/hybrid_retriever.py`  
**Primary Exit Benchmark:** `Base Recall@5 >= 0.88` — Reciprocal Rank Fusion First-Stage Score (*Cormack et al. (2009), SIGIR; Karpukhin et al. (2020), EMNLP*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_A2_I_Sandeep_23035010248_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_A2_I_Sandeep_23035010248_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/hybrid_retriever.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-a2-sandeep
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Owns Objective-1 First-Stage Hybrid Indexing (BM25 lexical + FAISS dense vectors + Reciprocal Rank Fusion candidate generation in hybrid_retriever.py); hands top-20 candidates cleanly to Ankur (Track A2-II, reranker_ablation.py) with zero code overlap.
- Commit only inside `code/src/hybrid_retriever.py`, `code/tests/test_hybrid_retriever.py`, and `tracks/track-a2-sandeep/`.
- Bring your updated `slides/CP00015_Track_A2_I_Sandeep_23035010248_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
