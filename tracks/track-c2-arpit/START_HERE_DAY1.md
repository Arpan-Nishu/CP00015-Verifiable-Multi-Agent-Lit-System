# Day-1 Quickstart & Access Card — Arpit Raj (`23035010680`)

**Cohort:** `CP00015` | **Track:** **Track C2: Adversarial QA Lead** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-c2-arpit` (plus `track-c2-arpit-obj1`, `track-c2-arpit-obj2`, `track-c2-arpit-obj3`) | **Owned Module:** `code/src/adversarial_corruptor.py`  
**Primary Exit Benchmark:** `Interception >= 92%` — Adversarial Corruption Interception Rate (*Zou et al. (2023); Cohort Adversarial Specification v1.0*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_C2_Arpit_Raj_23035010680_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_C2_Arpit_Raj_23035010680_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/adversarial_corruptor.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-c2-arpit
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Owns seeded synthetic perturbation benchmarks (seed=2026) stress-testing Track C1 verification gates.
- Commit only inside `code/src/adversarial_corruptor.py`, `code/tests/test_adversarial_corruptor.py`, and `tracks/track-c2-arpit/`.
- Bring your updated `slides/CP00015_Track_C2_Arpit_Raj_23035010680_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
