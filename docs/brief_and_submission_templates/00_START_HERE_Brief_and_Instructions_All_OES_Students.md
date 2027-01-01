# IIT Guwahati OES Data Science & Artificial Intelligence Capstone Project
## Official Project Brief, Google Drive Directory & Student Instructions (2026–2027)

**Programme:** Outreach Education and Skilling (OES), Mehta Family School of Data Science and Artificial Intelligence, Indian Institute of Technology Guwahati  
**Cohorts:** `CP00015` (10 Students) and `CP00019` (5 Students)  
**Mentor:** Arpan Nishu, Ph.D. Scholar (`246106004`), BSBE, IIT Guwahati (`n.arpan@iitg.ac.in`, `+91 6206947695`)  
**Duration:** 36 Weeks / 36 Credits (Phase I: Weeks 01–12, Phase II: Weeks 13–24, Phase III: Weeks 25–36)

## 1. Plain-English Project Brief
- **Cohort CP00015 (10 Students): Building an AI That Cannot Lie (Self-Verifying Multi-Agent Scientific Literature System)**  
  Builds a deterministic literature-to-ledger pipeline over open-access rheumatoid arthritis phytotherapy papers: PDF character-offset parsing (`A1`), hybrid BM25 + FAISS retrieval (`A2-I`) and Cross-Encoder neural reranking (`A2-II`, Objective-2 entry), schema-constrained extraction with International System of Units (SI) normalization (`B`), context-isolated Natural Language Inference (NLI) deletion gate (`C1`) stress-tested by seeded adversarial corruptions (`C2`), survivors-only SQLite SHA-256 hash ledger (`D1-I`), cross-study polarity & 10x dose-spread conflict detection (`D1-II`, Objective-2 entry), paired McNemar evaluation (`D2`), and Cohen's kappa audit dashboard (`D3`).  
  Repo: https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System | Portal: https://arpan-nishu.github.io/CP00015-Verifiable-Multi-Agent-Lit-System/
- **Cohort CP00019 (5 Students): Autonomous Discovery & Safe Protocol Compilation (Graph-RAG & AST Safety Compiler)**  
  Builds a security-first discovery-to-compiler pipeline: SciBERT JSON-LD knowledge-graph extraction (`A1`), inductive GraphSAGE link prediction into a locked protocol-planner bridge (`A2`), OWASP LLM01/LLM07 prompt-injection firewall (`C1`), offline PubMed/ChEMBL entity verifier + 150-attack red-team suite (`C2`), and a deterministic Python Abstract Syntax Tree (AST) static safety bio-linter with Opentrons dry-run verification (`D`).  
  Repo: https://github.com/Arpan-Nishu/CP00019-Autonomous-Discovery-GraphRAG-Compiler | Portal: https://arpan-nishu.github.io/CP00019-Autonomous-Discovery-GraphRAG-Compiler/

## 2. All 15 Non-Overlapping Student Allocations
| # | Student | Roll No. | Cohort & Track | Owned Module | Git Branch | Locked Exit Target |
|---|---|---|---|---|---|---|
| 01 | Asish Kumar Patra | `23035010036` | CP00015 · Track A1: Corpus Engineer | `code/src/corpus_parser.py` | `track-a1-asish` | Span Fidelity >= 99% |
| 02 | Sandeep | `23035010248` | CP00015 · Track A2-I: Hybrid Retrieval Lead | `code/src/hybrid_retriever.py` | `track-a2-sandeep` | Base Recall@5 >= 0.88 |
| 03 | Ankur | `23035010351` | CP00015 · Track A2-II: Reranking & Ablation (Obj-2) | `code/src/reranker_ablation.py` | `track-a2-obj2-ankur` | Rerank Recall@5 >= 0.91 |
| 04 | Vineet Kumar | `23035010416` | CP00015 · Track B: Extraction & SI Unit QA Lead | `code/src/si_unit_normalizer.py` | `track-b-vineet` | Unit Error < 2%, F1 >= 0.82 |
| 05 | Akash Chauhan | `23035010563` | CP00015 · Track C1: Verifier Architect | `code/src/nli_verifier.py` | `track-c1-akash` | 0.0% Survived Fabrication |
| 06 | Arpit Raj | `23035010680` | CP00015 · Track C2: Adversarial QA Lead | `code/src/adversarial_corruptor.py` | `track-c2-arpit` | Interception >= 92% |
| 07 | Sagar Pundir | `23035010935` | CP00015 · Track D1-I: Evidence Ledger Synthesizer | `code/src/evidence_synthesizer.py` | `track-d1-sagar` | 100% SHA-256 Lineage |
| 08 | Nitin Kushwah | `23035010381` | CP00015 · Track D1-II: Conflict Resolver (Obj-2) | `code/src/conflict_resolver.py` | `track-d1-obj2-nitin` | Conflict F1 >= 0.90 |
| 09 | Ujjwal Gupta | `23035011036` | CP00015 · Track D2: Evaluation & Significance | `code/src/benchmark_evaluator.py` | `track-d2-ujjwal` | McNemar p < 0.01 |
| 10 | Shivanya Rathaur | `23035010418` | CP00015 · Track D3: Audit UI & Agreement Lead | `code/src/audit_ui_kappa.py` | `track-d3-shivanya` | Cohen Kappa >= 0.75 |
| 11 | Hitendra K. Dewangan | `23035010313` | CP00019 · Track A1: Knowledge Graph Extraction | `code/src/kg_extractor.py` | `track-a1-hitendra` | Graph F1 >= 0.80 |
| 12 | Ashutosh Yadav | `23035010693` | CP00019 · Track A2: GraphSAGE Subgraph Synthesis | `code/src/graphsage_scorer.py` | `track-a2-ashutosh` | Hits@10 >= 0.75 |
| 13 | Sudhanshu Shekhar | `23035010297` | CP00019 · Track C1: Security Firewall Lead | `code/src/prompt_firewall.py` | `track-c1-sudhanshu` | Block >= 98%, FPR < 3% |
| 14 | Sumit Rana | `23035010608` | CP00019 · Track C2: Verifier & Red-Team Lead | `code/src/redteam_verifier.py` | `track-c2-sumit` | 0 Safety Breakouts |
| 15 | Vaishnavi Balkawade | `23035010029` | CP00019 · Track D: AST Safety Compiler Lead | `code/src/ast_protocol_compiler.py` | `track-d-vaishnavi` | 100% Static Safety |

## 3. Complete Google Drive Folder Directory (`00` through `06`)
| Folder | Included Files | When to Use | Purpose |
|---|---|---|---|
| `00_START_HERE_Brief_and_Objectives` | Brief & Instructions + 36-Week Objectives (PDF, DOCX, MD) | Day 1 (All 15) | Plain-English brief, all 15 track objectives, equations, Git setup, and 100-mark rubric. |
| `01_Universal_Submission_Templates` | Report (.docx/.tex/.pdf), 12-Slide PPTX/PDF (Grade A+), Approach Guide | Phases I, II & III | Official 14 pt Times New Roman report template, Grade A+ 19/19 defense deck, and 36-week guide. |
| `02_BiWeekly_15Day_Meeting_Templates` | 18 Grade A+ PPTX Decks + 3 Core PDFs + Index | Every 15-Day Review | Pick your named .pptx template and bring commit link, pytest log, and updated Slide 10 bar. |
| `03_Cohort_Charters_and_Kickoff_Decks` | Master, CP00015 & CP00019 Charters + Kickoff Decks (PDF/DOCX/PPTX) | Cohort Reference | Complete system architecture diagrams, locked schemas, worked checks, and credit gates. |
| `04_Self_Learning_Monographs_and_Labs` | 15 Track-Dedicated 150+ Page Textbooks (PDF/DOCX) + 12-Lab .ipynb | Self-Study (Weeks 1–36) | Separated cleanly into CP00015 (10 students) and CP00019 (5 students); zero external books needed. |
| `05_Student_Offer_and_Allocation_Letters` | 15 Signed Letterhead Offer/Allocation Letters (PDF/DOCX) + Combined PDF | Formal Records | Individual formal allocation & revised-track confirmation letters (set Drive per-student access if desired). |
| `06_Individual_Student_Complete_Kits_ZIP` | 15 Self-Contained Per-Student Starter .zip Bundles + Index | One-Click Download | Each named .zip bundles that student's textbook, labs, starter code, report/PPT templates, and letter. |

## 4. First 48 Hours Quick-Start Commands
```bash
git clone https://github.com/Arpan-Nishu/CP00015-Verifiable-Multi-Agent-Lit-System.git  # or CP00019 repo
git checkout <your-assigned-branch>
cd code && pytest -v
```
- Never push directly to `main` and never edit another teammate's module.
- Mock your upstream schema (`20`-row fixture at `seed = 2026`) from Week 01 so you never block on teammates.
- Bring 4 mandatory proofs to every 15-day review using your named `.pptx` in `02_BiWeekly_15Day_Meeting_Templates/`: (1) Git commit link, (2) green `pytest -v` output, (3) updated Slide 10 progress bar + 300-DPI white-background plot, and (4) next 15-day plan.

## 5. 100-Mark Assessment Rubric
| Assessment Criterion | Weight | Verified Evidence Required |
|---|---|---|
| 1. Code Quality, Git Hygiene & Unit Tests | **25 Marks** | Work strictly on assigned branch, never edit another track, >= 5 passing pytest tests, seed 2026. |
| 2. Mathematical & Statistical Rigor | **20 Marks** | Closed-form equations with symbol definitions, worked numerical checks, 95% CIs, and primary citations. |
| 3. Quantitative Exit Target & Ablation Study | **25 Marks** | Log Baseline 1 first, run ablations, diagnose top failure modes, and clear locked exit metric. |
| 4. Report & Presentation Craft | **20 Marks** | 14 pt TNR double-spaced report and pure-white 12-slide PPTX; 300-DPI white plots; zero unexplained acronyms. |
| 5. Bi-Weekly Consistency & Viva Defense | **10 Marks** | Attend every 15-day review with commit hash, pytest log, updated Slide 10 progress bar, and viva clarity. |
