# How to Approach Your 36-Week IITG OES DS&AI Capstone Project

**Cohorts:** `CP00015` (10 Students) & `CP00019` (5 Students) | **Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`, IIT Guwahati)

## 1. Day-1 Rule: Own Your Exact Non-Overlap Contract
Start immediately by mocking your upstream input schema (`JSONL` / `SQLite` / `Graph`) so you never block on another teammate. Never edit another student's module or push directly to `main`.

| # | Student (Roll No.) | Cohort & Track | Owned Module | Git Branch | Locked Exit Target |
|---|---|---|---|---|---|
| 01 | Asish Kumar Patra (`23035010036`) | CP00015 · Track A1: Corpus Engineer | `code/src/corpus_parser.py` | `track-a1-asish` | Span Fidelity >= 99% |
| 02 | Sandeep (`23035010248`) | CP00015 · Track A2-I: Hybrid Retrieval Lead | `code/src/hybrid_retriever.py` | `track-a2-sandeep` | Base Recall@5 >= 0.88 |
| 03 | Ankur (`23035010351`) | CP00015 · Track A2-II: Reranking & Ablation (Obj-2) | `code/src/reranker_ablation.py` | `track-a2-obj2-ankur` | Rerank Recall@5 >= 0.91 |
| 04 | Vineet Kumar (`23035010416`) | CP00015 · Track B: Extraction & SI Unit QA Lead | `code/src/si_unit_normalizer.py` | `track-b-vineet` | Unit Error < 2%, F1 >= 0.82 |
| 05 | Akash Chauhan (`23035010563`) | CP00015 · Track C1: Verifier Architect | `code/src/nli_verifier.py` | `track-c1-akash` | 0.0% Survived Fabrication |
| 06 | Arpit Raj (`23035010680`) | CP00015 · Track C2: Adversarial QA Lead | `code/src/adversarial_corruptor.py` | `track-c2-arpit` | Interception >= 92% |
| 07 | Sagar Pundir (`23035010935`) | CP00015 · Track D1-I: Evidence Ledger Synthesizer | `code/src/evidence_synthesizer.py` | `track-d1-sagar` | 100% SHA-256 Lineage |
| 08 | Nitin Kushwah (`23035010381`) | CP00015 · Track D1-II: Conflict Resolver (Obj-2) | `code/src/conflict_resolver.py` | `track-d1-obj2-nitin` | Conflict F1 >= 0.90 |
| 09 | Ujjwal Gupta (`23035011036`) | CP00015 · Track D2: Evaluation & Significance | `code/src/benchmark_evaluator.py` | `track-d2-ujjwal` | McNemar p < 0.01 |
| 10 | Shivanya Rathaur (`23035010418`) | CP00015 · Track D3: Audit UI & Agreement Lead | `code/src/audit_ui_kappa.py` | `track-d3-shivanya` | Cohen Kappa >= 0.75 |
| 11 | Hitendra K. Dewangan (`23035010313`) | CP00019 · Track A1: Knowledge Graph Extraction | `code/src/kg_extractor.py` | `track-a1-hitendra` | Graph F1 >= 0.80 |
| 12 | Ashutosh Yadav (`23035010693`) | CP00019 · Track A2: GraphSAGE Subgraph Synthesis | `code/src/graphsage_scorer.py` | `track-a2-ashutosh` | Hits@10 >= 0.75 |
| 13 | Sudhanshu Shekhar (`23035010297`) | CP00019 · Track C1: Security Firewall Lead | `code/src/prompt_firewall.py` | `track-c1-sudhanshu` | Block >= 98%, FPR < 3% |
| 14 | Sumit Rana (`23035010608`) | CP00019 · Track C2: Verifier & Red-Team Lead | `code/src/redteam_verifier.py` | `track-c2-sumit` | 0 Safety Breakouts |
| 15 | Vaishnavi Balkawade (`23035010029`) | CP00019 · Track D: AST Safety Compiler Lead | `code/src/ast_protocol_compiler.py` | `track-d-vaishnavi` | 100% Static Safety |

## 2. Five-Step Execution Rhythm (Every 15-Day Sprint)
1. **Read Your Self-Learning Monograph First:** Master your track's governing equation, worked example, and primary paper in `Self_Learning_Materials/`.
2. **Contract-First & Test-First:** Lock input/output schemas and write >= 5 `pytest` unit tests before optimizing models.
3. **Baseline Before Complexity:** Always log a clean deterministic baseline first (`seed = 2026`).
4. **Ablation & Honest Error Analysis:** Quantify what each component adds and diagnose your top 3 failure modes.
5. **Bi-Weekly Review Proof:** Bring (a) Git commit link, (b) green `pytest` output, (c) updated Slide 10 progress bar, and (d) next 15-day plan.

## 3. Complete Week-by-Week Execution Schedule (Weeks 01–36)
### Phase I (Weeks 01–12 · 12 Credits — Foundation, Schema & Baseline)
- **Week 01:** Read Charter & Self-Learning Monograph; clone repo & checkout assigned branch.
- **Week 02 (BW-01):** Lock upstream/downstream schema dataclasses & 20-row mock fixture.
- **Week 03:** Implement governing equation & verify Charter worked numerical check.
- **Week 04 (BW-02):** Write >= 5 `pytest` unit tests (`seed = 2026`) before modeling.
- **Week 05:** Implement deterministic Baseline 1 & log pilot score.
- **Week 06 (BW-03):** Build initial prototype of your owned module on pilot fixtures.
- **Week 07:** Add SHA-256 provenance hashing and malformed-input guards.
- **Week 08 (BW-04):** Benchmark prototype vs. Baseline 1; plot first 300-DPI white-bg figure.
- **Week 09:** Exchange 10-row sample output with downstream teammate (0 schema mismatches).
- **Week 10 (BW-05):** Draft Phase I Report (14 pt TNR template) & update 12-slide PPT.
- **Week 11:** Tag Phase I code & verify 100% `pytest` pass on clean environment.
- **Week 12 (BW-06):** **Phase I Formal Evaluation (12 Credits).**

### Phase II (Weeks 13–24 · 12 Credits — Full-Scale Model, Calibration & Ablation)
- **Week 13:** Scale to full 40+ papers / 150-attack dataset with SHA-256 manifest.
- **Week 14 (BW-07):** Implement primary full-scale algorithm/model.
- **Week 15:** Implement Baseline 2 comparator on identical zero-leakage splits.
- **Week 16 (BW-08):** Calibrate thresholds strictly inside validation fold.
- **Week 17:** Run component-removal ablation study.
- **Week 18 (BW-09):** Compute 95% bootstrap CIs & McNemar/permutation p-values.
- **Week 19:** Audit top 20 errors and build concrete failure taxonomy.
- **Week 20 (BW-10):** Apply targeted mitigations & clear locked exit threshold.
- **Week 21:** Profile latency, memory, and multi-seed stability (`mean ± SD`).
- **Week 22 (BW-11):** Draft Phase II Report & update PPT with 300-DPI benchmark/ablation plots.
- **Week 23:** Audit equations, All-Borders tables, captions, abbreviations & citations.
- **Week 24 (BW-12):** **Phase II Formal Evaluation (12 Credits).**

### Phase III (Weeks 25–36 · 12 Credits — Live Integration, Blind Test & Viva)
- **Week 25:** Swap mock fixtures for live upstream teammate outputs.
- **Week 26 (BW-13):** Joint end-to-end integration test with downstream teammate.
- **Week 27:** Full cohort pipeline dry-run (CP00015 all 10 tracks; CP00019 all 5 tracks).
- **Week 28 (BW-14):** Adversarial & red-team stress-testing across integrated pipeline.
- **Week 29:** Run ONE clean evaluation pass on held-out blind test set & SHA-256 log.
- **Week 30 (BW-15):** Verify 100% reverse provenance lineage audit.
- **Week 31:** Package reproducible deployment artifact (Docker/Colab/CLI + pinned deps).
- **Week 32 (BW-16):** Assemble complete Final Capstone Report (Sections 1–7 + References).
- **Week 33:** Finalize 12-slide Defense PPT (pure-white standard, Slide 10 at 100%).
- **Week 34 (BW-17):** Timed mock viva defense (10-min talk + 5-min Q&A).
- **Week 35:** Final pre-submission audit (Git merge readiness, zero plagiarism, MD5 parity).
- **Week 36 (BW-18):** **Phase III Final Capstone Viva & 36-Credit Completion.**

## 4. 100-Mark Self-Audit Rubric
- Code Quality, Git Hygiene & Tests: **25 Marks** | Mathematical & Statistical Rigor: **20 Marks** | Quantitative Exit Target & Ablation: **25 Marks** | PPT & Report Craft: **20 Marks** | Bi-Weekly Consistency & Viva Q&A: **10 Marks**.

## 5. Using Your Submission Templates
- **Presentation Template:** `IITG_OES_Capstone_Presentation_Submission_Template_2026.pptx` (12 slides, pure-white academic standard, 300-DPI white-background figures, zero unexplained acronyms).
- **Report Template:** `IITG_OES_Capstone_Report_Submission_Template_2026.docx` & `.tex` (14 pt Times New Roman, 2.0x spacing, Page-1 Cover, Page-2 Abstract + Index Terms, All-Borders tables, `Table 1:` captions, below-figure explanations).
- **Mandatory Formula Standard:** Every metric requires closed-form equation + symbol definitions + worked numerical check + primary peer-reviewed citation.

## 4. Six Mistakes to Avoid
1. Waiting on upstream teammates instead of using mock fixtures.
2. Reporting metrics without a baseline, confidence interval, or `seed = 2026`.
3. Data leakage across train/validation/test splits.
4. Unexplained acronyms or dark-mode IDE screenshots on slides.
5. Pushing untested code directly to `main` or modifying another track's files.
6. Any fabricated citation, log, or metric (strict zero tolerance).
