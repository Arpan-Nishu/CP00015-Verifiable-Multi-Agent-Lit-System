# A1 Phase I candidate 1.0.0-rc.2

VERSION identifies this unsigned candidate. The internal development label is unchanged. The proof and evidence directories describe RC1 at its original snapshot. No RC2 tag has been issued.

Run from the repository root with the existing dependencies. Set A1_PAPERS to the absolute path of the local PDF directory containing PMCID.pdf files and A1_RESULTS to a new directory outside Git on approved encrypted storage. The example uses PowerShell.

    python -m pytest -v --disable-socket code/tests
    python code/src/corpus_parser.py --pilot --papers "$env:A1_PAPERS" --out "$env:A1_RESULTS-pilot"
    python tracks/track-a1-asish/engineering/benchmark.py
    python tracks/track-a1-asish/engineering/verify.py "$env:A1_RESULTS"

Use --all instead of --pilot with a fresh output path for all 44 documents. Pilot is pilot_gpt_6 pending formal confirmation. The 44 documents are previously examined regression data. Keep raw data and outputs private. Withhold PMC10256327_C0006 from downstream use pending review. This does not modify the raw digest. The module-style invocation conflicts with Python's code module. Use the direct script pending mentor guidance.

Three warm timing passes measure PDF read through JSONL serialization, excluding imports, final sealing and disk output. Memory is a separate process with cumulative process peak. Preserve all failures and original CSVs. Span equality does not establish source completeness.

## RC2 compatibility

The layout correction resumes aligned prose below tables and separates a rotated References cell. The six pilot papers yield 285 passages with root `0c39d243aff931068529227077e49c74dd0f28d871d49401156642094bbe4d81`. All 44 yield 2,361 with the root checked by benchmark.py. The 50 ms target remains open.

Use the corpus root together with chunk_id. Compared with RC1, 243 existing IDs have changed records, including 68 in the pilot. Rebuild indexes, offsets and retrieval fixtures before switching. Keep RC1 handoffs pinned to RC1. Verify the original signed files at fc5f86a separately.
