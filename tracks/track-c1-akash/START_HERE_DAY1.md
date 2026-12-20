# Day-1 Quickstart & Access Card — Akash Chauhan (`23035010563`)

**Cohort:** `CP00015` | **Track:** **Track C1: Verifier Architect** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-c1-akash` (plus `track-c1-akash-obj1`, `track-c1-akash-obj2`, `track-c1-akash-obj3`) | **Owned Module:** `code/src/nli_verifier.py`  
**Primary Exit Benchmark:** `0.0% Fabrication` — Context-Isolated Entailment Gate & Fabrication Rate (*He et al. (2023), ICLR (DeBERTa-v3); Song et al. (2026)*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_C1_Akash_Chauhan_23035010563_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_C1_Akash_Chauhan_23035010563_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/nli_verifier.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-c1-akash
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Owns context-isolated sentence entailment scoring and hard-deletion veto gate between Track B and Track D1-I/D1-II.
- Commit only inside `code/src/nli_verifier.py`, `code/tests/test_nli_verifier.py`, and `tracks/track-c1-akash/`.
- Bring your updated `slides/CP00015_Track_C1_Akash_Chauhan_23035010563_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
