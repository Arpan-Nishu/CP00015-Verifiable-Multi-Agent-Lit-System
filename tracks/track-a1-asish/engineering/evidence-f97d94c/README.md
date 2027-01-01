# Windows benchmark evidence

Parser commit `f97d94c614dfc4e1c696e055147166625e960af3` · seed 2026 · Windows

The four CSVs come from the earlier three-pass benchmark with matching parser bytes. Line endings are normalized to LF. The pytest summary is a fresh offline run on the published checkout. The original verbose log remains local.

The pilot is part of the 44-paper corpus. All 2,327 emitted passages matched their canonical text slices. This checks offsets and does not establish PDF extraction completeness. Screening flagged PMC10256327_C0006 for review and retained 2,326 passages. Raw measurements include the flagged passage.

Median time through serialization was 43.795 ms for the pilot and 51.849 ms overall. Only 21 of 44 paper medians met the strict sub-50 ms target. All 44 were under 500 ms. Peak process memory was 134.132 MB.

Full output root `22f713aca9b4ce2fd571c06df2494096b7cccfa40787fecc2f8813ab4ba8becc`
