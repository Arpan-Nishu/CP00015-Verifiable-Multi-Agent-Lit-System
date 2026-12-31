# Day-1 Quickstart & Access Card — Shreya Chhabra (`23035010282`)

**Cohort:** `CP00015` | **Track:** **Track B1: Constrained QLoRA Extraction Lead** | **Entry Stream:** Objective `1`  
**Git Branch:** `track-b1-shreya` (plus `track-b1-shreya-obj1`, `track-b1-shreya-obj2`, `track-b1-shreya-obj3`) | **Owned Module:** `code/src/qlora_extractor.py`  
**Primary Exit Benchmark:** `Field F1 >= 0.82, 0% Invalid JSON` — Constrained Slot-Level Extraction F1 & Schema Compliance (*Dettmers et al. (2023), NeurIPS (QLoRA); Willard & Louf (2023), Outlines FSM*)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering, IIT Guwahati) | **Programme:** Outreach Education and Skilling (OES), IIT Guwahati

---

## 1. Study Your Complete Self-Contained Textbook First (No External Handbooks Needed)
Open `self_learning/CP00015_Track_B1_Shreya_Chhabra_23035010282_Self_Learning_Monograph.pdf` (or `.docx`). Every biological concept, mathematical derivation, hand-worked example, Python coding lab, debugging playbook, 36-week deliverable, and viva answer is inside that single volume.

## 2. Three Ways to Run Your Labs & Starter Code in Under 5 Minutes

### Way A — Zero-Install Browser Execution (Free Google Colab)
1. Open [https://colab.research.google.com](https://colab.research.google.com) (or click **Open in Colab** on the cohort Web Student Portal `docs/index.html`).
2. Upload `self_learning/CP00015_Track_B1_Shreya_Chhabra_23035010282_Self_Learning_Labs.ipynb` and click **Runtime -> Run all**.

### Way B — Local Laptop Verification (`code/` inside this ZIP)
```bash
cd code
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 src/qlora_extractor.py
```

### Way C — Official GitHub Branch & Pull Request Workflow
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout track-b1-shreya
python3 -m pytest -v code/tests/
```
- **Non-Overlap Contract Boundary:** Owns 4-bit NormalFloat (NF4) QLoRA adapter fine-tuning and Outlines finite-state JSON grammar decoding (`qlora_extractor.py`) between Track A2-II (Ankur, `reranker_ablation.py`) and Track B (Vineet Kumar, `si_unit_normalizer.py`) with zero code overlap.
- Commit only inside `code/src/qlora_extractor.py`, `code/tests/test_qlora_extractor.py`, and `tracks/track-b1-shreya/`.
- Bring your updated `slides/CP00015_Track_B1_Shreya_Chhabra_23035010282_BiWeekly_15Day_Meeting_Template.pptx` every 15 days.
