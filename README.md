# CP00015: Building an AI That Cannot Lie (Self-Verifying Multi-Agent Literature Extraction)

**Programme:** Indian Institute of Technology Guwahati (`IITG`) — Outreach Education and Skilling (`OES`) B.Sc. (Hons.) in Data Science & AI (36 Credits, Phases I–III)  
**Project Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Dept. of Biosciences and Bioengineering)  
**Doctoral Supervisor:** Prof. Nanda Kishore (`nkishore@iitg.ac.in`, Dept. of Chemical Engineering)

Context-isolated biomedical literature extraction anchored in Rheumatoid Arthritis phytochemical papers with zero-fabrication verification.

## System Architecture

```mermaid
flowchart LR
    A1["Track A1: Corpus Parser"] --> A2["Track A2: Hybrid RRF"]
    A2 --> B1["Track B1: QLoRA Extractor"]
    B1 --> B2["Track B2: Unit QA"]
    A2 -->|Raw Sentences Bypass| C1["Track C1: Blind Verifier"]
    B2 --> C1
    C2["Track C2: Red-Team Traps"] --> C1
    C1 --> D1["Track D1: SHA-256 SQLite"]
    D1 --> D2["Track D2: Baselines & McNemar"]
    D1 --> D3["Track D3: Audit UI & Kappa"]
```

## Student Tracks & Feature Branches (9 Parallel Tracks)

| Roll No. | Student | Track & Role | Branch | Owned Module | Examiner KPI |
|---|---|---|---|---|---|
| `23035010036` | Asish Kumar Patra | Track A1: Corpus Engineer | `track-a1-asish` | `code/src/corpus_parser.py` | `Span Fidelity >= 99%` |
| `23035010248` | Sandeep | Track A2: Retrieval Engineer | `track-a2-sandeep` | `code/src/hybrid_retriever.py` | `Recall@5 >= 0.88` |
| `23035010381` | Nitin Kushwah | Track B1: Fine-Tuning Lead | `track-b1-nitin` | `code/src/qlora_extractor.py` | `Extraction F1 >= 0.82` |
| `23035010416` | Vineet Kumar | Track B2: Extraction QA & Unit Normalizer | `track-b2-vineet` | `code/src/si_unit_normalizer.py` | `Unit Error < 2%` |
| `23035010563` | Akash Chauhan | Track C1: Verifier Architect | `track-c1-akash` | `code/src/nli_verifier.py` | `0.0% Fabrication` |
| `23035010680` | Arpit Raj | Track C2: Adversarial QA Lead | `track-c2-arpit` | `code/src/adversarial_corruptor.py` | `Interception >= 92%` |
| `23035010935` | Sagar Pundir | Track D1: Synthesizer Lead | `track-d1-sagar` | `code/src/evidence_synthesizer.py` | `100% SHA-256 Lineage` |
| `23035011036` | Ujjwal Gupta | Track D2: Evaluation Lead | `track-d2-ujjwal` | `code/src/benchmark_evaluator.py` | `McNemar p < 0.01` |
| `23035010418` | Shivanya Rathaur | Track D3: Audit UI & Agreement Lead | `track-d3-shivanya` | `code/src/audit_ui_kappa.py` | `Cohen Kappa >= 0.75` |

## Quickstart & Deterministic Verification

```bash
cd code
pip install -r requirements.txt
pytest -v
```

## 15-Day Bi-Weekly Review & Visual Work-Done Standard
1. Work strictly on your assigned `track-*` branch off `main`.
2. Update `tracks/<your-branch>/WEEKLY_LOG.md` and `tracks/<your-branch>/*_BiWeekly_15Day_Meeting_Template.pptx` with visual progress bars, generated benchmark plots, and error logs (Grade `A+` `19/19` under TeXPad SlideKit).
3. Open a Pull Request into `main` only after `pytest -v` passes `100%` locally.
