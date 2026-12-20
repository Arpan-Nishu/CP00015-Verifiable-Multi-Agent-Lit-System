# Day-1 Quickstart & Access Card — Ujjwal Gupta (`23035011036`)

**Cohort:** `CP00015` | **Track:** **Track D2: Evaluation & Significance Lead** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-d2-ujjwal` (plus `track-d2-ujjwal-obj1`, `track-d2-ujjwal-obj2`, `track-d2-ujjwal-obj3`) | **Owned Module:** `code/src/benchmark_evaluator.py`  
**Primary Exit Benchmark:** `McNemar p < 0.01` — Paired McNemar Chi-Squared Significance (*McNemar (1947), Psychometrika; Dietterich (1998), Neural Computation*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_D2_Ujjwal_Gupta_23035011036_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_D2_Ujjwal_Gupta_23035011036_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/benchmark_evaluator.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-d2-ujjwal
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Owns three-baseline comparison wrappers, paired bootstrap intervals, and McNemar significance testing across the full CP00015 pipeline.
- Commit only inside `code/src/benchmark_evaluator.py`, `code/tests/test_benchmark_evaluator.py`, and `tracks/track-d2-ujjwal/`.
- Bring your updated `slides/CP00015_Track_D2_Ujjwal_Gupta_23035011036_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
