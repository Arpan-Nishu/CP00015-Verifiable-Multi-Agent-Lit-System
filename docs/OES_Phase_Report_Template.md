# IIT Guwahati OES Capstone Report Template — Project CP00015

**Continuing Official Title (Keep Base Title Identical Across Phases I, II, III):**  
*Building an AI That Cannot Lie: A Self-Verifying Multi-Agent System for Scientific Literature — Phase [I / II / III]*

**Student Name:** `<Full Name>` | **Roll No.:** `<2303501XXXX>` | **Track:** `<Track A1..D3>`  
**Branch:** `<track-xx-name>` | **Programme:** B.Sc. (Hons.) in Data Science & AI (12 Credits)  
**Mentor:** Arpan Nishu (`n.arpan@iitg.ac.in`), Dept. of Biosciences and Bioengineering, IIT Guwahati  
**Programme Office:** Outreach Education and Skilling (OES), Mehta Family School of Data Science & AI, IIT Guwahati  

---

## 1. Phase Continuity & Prior Report Citation *(Mandatory for Phase II & Phase III)*
- **Prior Stage Cited:** *(Phase I students write "Baseline Phase I charter initialization"; Phase II students explicitly cite their Phase I report (`v1.0-phase1`); Phase III students cite both Phase I (`v1.0`) and Phase II (`v2.0`).)*
- **Measured Delta Since Preceding Phase:** State exact quantitative deltas (e.g., Recall@5 `0.81 -> 0.89`, Fabrication Rate `0.0%`).

## 2. Role Summary, AI vs. ML Boundary & Prerequisite Coursework
- Explain clearly what belongs to **AI** (symbolic rules, `schema_v1.json`, hard-deletion Verifier logic) vs. **ML** ($\mathrm{ML} \subset \mathrm{AI}$: QLoRA adapters, DeBERTa-v3 NLI).
- State per-tool **mathematical mechanism, merits, and explicit limitations**.
- Cite completed online AI/ML coursework (`NPTEL ML`, `DeepLearning.AI NLP`, `Hugging Face PEFT`).

## 3. Data Governance (Sourcing, Safety, Anti-Misuse & Segregation)
- **How Data Was Obtained:** Peer-reviewed PubMed Central / Europe PMC PDFs (`Class [A]`) + seeded corruptions (`Class [S]`).
- **Data Safety:** Offline execution + append-only SHA-256 checksums.
- **Anti-Misuse Controls:** Document-disjoint hashing against **unknowing leakage**; fixed seeds and locked blind tests blocking **knowing misuse**.
- **Physical Data Segregation:** Raw PDFs, Week-1 pilot, Phase II train/val, and locked 15-paper blind split.

## 4. Formal Mathematical Definitions & Experimental Results
- Every equation MUST include closed-form notation, symbol definitions (`Here ... denotes ...`), a concrete worked value or benchmark interpretation, and primary citations (`Manning et al. 2008`, `Cohen 1960`, `Hu et al. 2022`, `Dettmers et al. 2023`).
- Use `Table N: <Details>` colon captions, full grid borders, expanded acronyms on first use + sorted Abbreviations list, and `pytest -v` output evidence.
