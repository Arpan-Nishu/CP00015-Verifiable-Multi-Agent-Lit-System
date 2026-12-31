# CP00015: Building an AI That Cannot Lie: A Self-Verifying Multi-Agent System for Scientific Literature

**Programme:** Indian Institute of Technology Guwahati (`IITG`) — Outreach Education and Skilling (`OES`) B.Sc. (Hons.) in Data Science & Artificial Intelligence (`36` Credits across Phases I, II, and III)  
**Project Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, Ph.D. Scholar, Roll No. `246106004`, Dept. of Biosciences and Bioengineering, IIT Guwahati)  
**Programme Governance:** Outreach Education and Skilling (`OES`), Mehta Family School of Data Science & Artificial Intelligence, IIT Guwahati  
**Interactive Student Learning Portal:** Open [`docs/index.html`](docs/index.html) (or GitHub Pages) for one-click Self-Learning Textbooks, Word exports, 15-Day Slide Templates, and **Google Colab** Interactive Python Labs.

> **Non-Overlap Sub-Track Architecture (`CP00015`):** **Ankur (`23035010351`)** starts directly at **Track A2 Objective 2** (`reranker_ablation.py`, branch `track-a2-obj2-ankur`) downstream of **Sandeep** (`Track A2-I`, `hybrid_retriever.py`); **Shreya Chhabra (`23035010282`)** owns **Track B1** (`qlora_extractor.py`, branch `track-b1-shreya`, 4-bit QLoRA & Outlines finite-state JSON extraction) upstream of **Vineet Kumar** (`Track B` / `B2`, `si_unit_normalizer.py`, SI unit normalization & null-enum QA); and **Nitin Kushwah (`23035010381`)** starts directly at **Track D1 Objective 2** (`conflict_resolver.py`, branch `track-d1-obj2-nitin`) downstream of **Sagar Pundir** (`Track D1-I`, `evidence_synthesizer.py`)—guaranteeing 0% code overlap.

## System Architecture

```mermaid
flowchart LR
    A1["Track A1: Corpus Parser"] --> A2I["Track A2-I (Obj-1): Hybrid RRF"]
    A2I --> A2II["Track A2-II (Obj-2, Ankur): Cross-Encoder Reranker"]
    A2II --> B1["Track B1 (Shreya): QLoRA & Outlines JSON Extractor"]
    B1 --> B2["Track B (Vineet): SI Unit Normalizer & QA"]
    A2I -->|Raw Sentence Bypass| C1["Track C1: Context-Isolated NLI Veto"]
    B2 --> C1
    C2["Track C2: 600+ Seeded Traps"] --> C1
    C1 --> D1I["Track D1-I (Obj-1): SHA-256 SQLite Ledger"]
    D1I --> D1II["Track D1-II (Obj-2, Nitin): Cross-Study Conflict Resolver"]
    D1II --> D2["Track D2: 3 Baselines & McNemar"]
    D1II --> D3["Track D3: Cohen Kappa & Audit UI"]
```

## Student Tracks, Branches & Self-Contained 10-Chapter Textbooks (11 Non-Overlapping Tracks)

| Roll No. | Student | Track & Role | Git Branch | Owned Module | Exit KPI | Self-Learning Monograph & Colab |
|---|---|---|---|---|---|---|
| `23035010036` | **Asish Kumar Patra** | Track A1: Corpus Engineer | `track-a1-asish` | `code/src/corpus_parser.py` | `Span Fidelity >= 99%` | [PDF](tracks/track-a1-asish/self_learning/CP00015_Track_A1_Asish_Kumar_Patra_23035010036_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-a1-asish/tracks/track-a1-asish/self_learning/CP00015_Track_A1_Asish_Kumar_Patra_23035010036_Self_Learning_Labs.ipynb) |
| `23035010248` | **Sandeep** | Track A2-I: Hybrid Retrieval Lead | `track-a2-sandeep` | `code/src/hybrid_retriever.py` | `Base Recall@5 >= 0.88` | [PDF](tracks/track-a2-sandeep/self_learning/CP00015_Track_A2_I_Sandeep_23035010248_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-a2-sandeep/tracks/track-a2-sandeep/self_learning/CP00015_Track_A2_I_Sandeep_23035010248_Self_Learning_Labs.ipynb) |
| `23035010351` | **Ankur** | Track A2-II: Reranking & Retrieval Ablation Lead (Obj-2 Entry) | `track-a2-obj2-ankur` | `code/src/reranker_ablation.py` | `Rerank Recall@5 >= 0.91` | [PDF](tracks/track-a2-obj2-ankur/self_learning/CP00015_Track_A2_II_Ankur_23035010351_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-a2-obj2-ankur/tracks/track-a2-obj2-ankur/self_learning/CP00015_Track_A2_II_Ankur_23035010351_Self_Learning_Labs.ipynb) |
| `23035010282` | **Shreya Chhabra** | Track B1: Constrained QLoRA Extraction Lead | `track-b1-shreya` | `code/src/qlora_extractor.py` | `Field F1 >= 0.82, 0% Invalid JSON` | [PDF](tracks/track-b1-shreya/self_learning/CP00015_Track_B1_Shreya_Chhabra_23035010282_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-b1-shreya/tracks/track-b1-shreya/self_learning/CP00015_Track_B1_Shreya_Chhabra_23035010282_Self_Learning_Labs.ipynb) |
| `23035010416` | **Vineet Kumar** | Track B: Constrained Extraction & SI Unit QA Lead | `track-b-vineet` | `code/src/si_unit_normalizer.py` | `Unit Error < 2%, F1 >= 0.82` | [PDF](tracks/track-b-vineet/self_learning/CP00015_Track_B_Vineet_Kumar_23035010416_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-b-vineet/tracks/track-b-vineet/self_learning/CP00015_Track_B_Vineet_Kumar_23035010416_Self_Learning_Labs.ipynb) |
| `23035010563` | **Akash Chauhan** | Track C1: Verifier Architect | `track-c1-akash` | `code/src/nli_verifier.py` | `0.0% Fabrication` | [PDF](tracks/track-c1-akash/self_learning/CP00015_Track_C1_Akash_Chauhan_23035010563_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-c1-akash/tracks/track-c1-akash/self_learning/CP00015_Track_C1_Akash_Chauhan_23035010563_Self_Learning_Labs.ipynb) |
| `23035010680` | **Arpit Raj** | Track C2: Adversarial QA Lead | `track-c2-arpit` | `code/src/adversarial_corruptor.py` | `Interception >= 92%` | [PDF](tracks/track-c2-arpit/self_learning/CP00015_Track_C2_Arpit_Raj_23035010680_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-c2-arpit/tracks/track-c2-arpit/self_learning/CP00015_Track_C2_Arpit_Raj_23035010680_Self_Learning_Labs.ipynb) |
| `23035010935` | **Sagar Pundir** | Track D1-I: Evidence Ledger Synthesizer Lead | `track-d1-sagar` | `code/src/evidence_synthesizer.py` | `100% SHA-256 Lineage` | [PDF](tracks/track-d1-sagar/self_learning/CP00015_Track_D1_I_Sagar_Pundir_23035010935_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-d1-sagar/tracks/track-d1-sagar/self_learning/CP00015_Track_D1_I_Sagar_Pundir_23035010935_Self_Learning_Labs.ipynb) |
| `23035010381` | **Nitin Kushwah** | Track D1-II: Cross-Study Conflict & Discrepancy Lead (Obj-2 Entry) | `track-d1-obj2-nitin` | `code/src/conflict_resolver.py` | `Conflict F1 >= 0.90` | [PDF](tracks/track-d1-obj2-nitin/self_learning/CP00015_Track_D1_II_Nitin_Kushwah_23035010381_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-d1-obj2-nitin/tracks/track-d1-obj2-nitin/self_learning/CP00015_Track_D1_II_Nitin_Kushwah_23035010381_Self_Learning_Labs.ipynb) |
| `23035011036` | **Ujjwal Gupta** | Track D2: Evaluation & Significance Lead | `track-d2-ujjwal` | `code/src/benchmark_evaluator.py` | `McNemar p < 0.01` | [PDF](tracks/track-d2-ujjwal/self_learning/CP00015_Track_D2_Ujjwal_Gupta_23035011036_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-d2-ujjwal/tracks/track-d2-ujjwal/self_learning/CP00015_Track_D2_Ujjwal_Gupta_23035011036_Self_Learning_Labs.ipynb) |
| `23035010418` | **Shivanya Rathaur** | Track D3: Audit UI & Agreement Lead | `track-d3-shivanya` | `code/src/audit_ui_kappa.py` | `Cohen Kappa >= 0.75` | [PDF](tracks/track-d3-shivanya/self_learning/CP00015_Track_D3_Shivanya_Rathaur_23035010418_Self_Learning_Monograph.pdf) &middot; [Colab](https://colab.research.google.com/github/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System/blob/track-d3-shivanya/tracks/track-d3-shivanya/self_learning/CP00015_Track_D3_Shivanya_Rathaur_23035010418_Self_Learning_Labs.ipynb) |

## Day-1 Student Access & Verification

```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git
cd CP00015-Verifiable-Multi-Agent-Lit-System
git checkout <your-branch>
python3 -m pip install -r code/requirements.txt
python3 -m pytest -v code/tests/
```
