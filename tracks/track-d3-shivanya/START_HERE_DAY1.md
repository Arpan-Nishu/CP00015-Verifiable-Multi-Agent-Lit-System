# Day-1 Quickstart & Access Card — Shivanya Rathaur (`23035010418`)

**Cohort:** `CP00015` | **Track:** **Track D3: Audit UI & Agreement Lead** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-d3-shivanya` (plus `track-d3-shivanya-obj1`, `track-d3-shivanya-obj2`, `track-d3-shivanya-obj3`) | **Owned Module:** `code/src/audit_ui_kappa.py`  
**Primary Exit Benchmark:** `Cohen Kappa >= 0.75` — Chance-Corrected Inter-Annotator Agreement (*Cohen (1960), Educational & Psychological Measurement; Landis & Koch (1977)*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_D3_Shivanya_Rathaur_23035010418_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_D3_Shivanya_Rathaur_23035010418_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/audit_ui_kappa.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-d3-shivanya
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Owns inter-annotator Cohen's kappa reconciliation, append-only JSONL audit logs, and Streamlit span/conflict visualization dashboard.
- Commit only inside `code/src/audit_ui_kappa.py`, `code/tests/test_audit_ui_kappa.py`, and `tracks/track-d3-shivanya/`.
- Bring your updated `slides/CP00015_Track_D3_Shivanya_Rathaur_23035010418_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
