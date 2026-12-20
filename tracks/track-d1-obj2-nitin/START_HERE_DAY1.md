# Day-1 Quickstart & Access Card — Nitin Kushwah (`23035010381`)

**Cohort:** `CP00015` | **Track:** **Track D1-II: Cross-Study Conflict & Discrepancy Lead (Obj-2 Entry)** | **Entry Stream:** Objective `2`  
**Git Branch:** `track-d1-obj2-nitin` (plus `track-d1-obj2-nitin-obj1`, `track-d1-obj2-nitin-obj2`, `track-d1-obj2-nitin-obj3`) | **Owned Module:** `code/src/conflict_resolver.py`  
**Primary Exit Benchmark:** `Conflict F1 >= 0.90` — Cross-Study Contradiction F1 & Dose-Spread Ratio (*De Marneffe et al. (2008), ACL; Higgins et al. (2003), BMJ (Heterogeneity)*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

> **Formal Written Confirmation of Revised Allocation:** Formally confirmed revised allocation from prior Track B allocation to CP00015 Track D1-II (Objective-2 Entry: Cross-Study Conflict & Discrepancy Resolution Lead) under Mentor Arpan Nishu's guidance, completing the full 36-credit Phases I--III progression.

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_D1_II_Nitin_Kushwah_23035010381_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_D1_II_Nitin_Kushwah_23035010381_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/conflict_resolver.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-d1-obj2-nitin
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Starts directly from Track D1 Objective 2 (conflict_resolver.py: Cross-Study Outcome Polarity Contradiction Detection, Normalized Dose-Spread Discrepancy Scoring, and Assay-Context Stratification) over EvidenceRecord tuples so there is 0% overlap with Sagar Pundir (Track D1-I).
- Commit only inside `code/src/conflict_resolver.py`, `code/tests/test_conflict_resolver.py`, and `tracks/track-d1-obj2-nitin/`.
- Bring your updated `slides/CP00015_Track_D1_II_Nitin_Kushwah_23035010381_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
