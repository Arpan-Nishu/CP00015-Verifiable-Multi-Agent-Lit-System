# Day-1 Quickstart & Access Card — Asish Kumar Patra (`23035010036`)

**Cohort:** `CP00015` | **Track:** **Track A1: Corpus Engineer** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-a1-asish` (plus `track-a1-asish-obj1`, `track-a1-asish-obj2`, `track-a1-asish-obj3`) | **Owned Module:** `code/src/corpus_parser.py`  
**Primary Exit Benchmark:** `Span Fidelity >= 99%` — Character-Offset Span Fidelity (*Lewis et al. (2020), NeurIPS; PyMuPDF Spec*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_A1_Asish_Kumar_Patra_23035010036_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_A1_Asish_Kumar_Patra_23035010036_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/corpus_parser.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-a1-asish
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Owns deterministic PDF/GROBID parsing and character-offset PassageChunk emission upstream of Track A2-I (Sandeep) and Track A2-II (Ankur).
- Commit only inside `code/src/corpus_parser.py`, `code/tests/test_corpus_parser.py`, and `tracks/track-a1-asish/`.
- Bring your updated `slides/CP00015_Track_A1_Asish_Kumar_Patra_23035010036_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
