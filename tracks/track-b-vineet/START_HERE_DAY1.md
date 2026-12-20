# Day-1 Quickstart & Access Card — Vineet Kumar (`23035010416`)

**Cohort:** `CP00015` | **Track:** **Track B: Constrained Extraction & SI Unit QA Lead** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-b-vineet` (plus `track-b-vineet-obj1`, `track-b-vineet-obj2`, `track-b-vineet-obj3`) | **Owned Module:** `code/src/si_unit_normalizer.py`  
**Primary Exit Benchmark:** `Unit Error < 2%, F1 >= 0.82` — Deterministic Unit Error Rate & Constrained Field F1 (*BIPM SI Brochure (9th Ed., 2019); Dettmers et al. (2023), NeurIPS*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_B_Vineet_Kumar_23035010416_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_B_Vineet_Kumar_23035010416_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/si_unit_normalizer.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-b-vineet
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Consolidates Track B deterministic International System of Units (SI) normalization, null-enum disambiguation, and Outlines/QLoRA ExtractedRow contract QA between Track A2 and Track C1.
- Commit only inside `code/src/si_unit_normalizer.py`, `code/tests/test_si_unit_normalizer.py`, and `tracks/track-b-vineet/`.
- Bring your updated `slides/CP00015_Track_B_Vineet_Kumar_23035010416_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
