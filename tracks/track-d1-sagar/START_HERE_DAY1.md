# Day-1 Quickstart & Access Card — Sagar Pundir (`23035010935`)

**Cohort:** `CP00015` | **Track:** **Track D1-I: Evidence Ledger Synthesizer Lead** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-d1-sagar` (plus `track-d1-sagar-obj1`, `track-d1-sagar-obj2`, `track-d1-sagar-obj3`) | **Owned Module:** `code/src/evidence_synthesizer.py`  
**Primary Exit Benchmark:** `100% SHA-256 Lineage` — Cryptographic Ledger Integrity & Zero-Leak Persistence (*NIST FIPS 180-4 (SHA-256); Codd (1970), Commun. ACM*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_D1_I_Sagar_Pundir_23035010935_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_D1_I_Sagar_Pundir_23035010935_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/evidence_synthesizer.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-d1-sagar
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Owns Objective-1 Survivors-Only SQLite ACID Persistence, Append-Only SHA-256 Provenance Hash Chains, and CSV/BibTeX Lineage Export (evidence_synthesizer.py); pairs cleanly with Nitin Kushwah (Track D1-II, conflict_resolver.py) with zero overlap.
- Commit only inside `code/src/evidence_synthesizer.py`, `code/tests/test_evidence_synthesizer.py`, and `tracks/track-d1-sagar/`.
- Bring your updated `slides/CP00015_Track_D1_I_Sagar_Pundir_23035010935_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
