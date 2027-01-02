# RC2 pilot review

All 285 emitted spans matched the canonical text. The descriptive Wilson lower bound is 98.6700% at 95% confidence. Overlap limits independence. This check cannot detect all omissions or establish reading order throughout a paper.

| Case | Observation | Interpretation |
|---|---|---|
| Sidebar | PMC10264675 p. 1 retains a license phrase only in canonical text | Canonical text includes material outside emitted chunks. |
| Footnote | PMC10264675 p. 2 buffers abbreviations | Retrieve separately if definitions are needed. |
| Header reuse | PMC10808767 p. 4 isolates the table phrase while similar wording occurs in C0010 | Phrase matching alone can misclassify table leakage. |
| Sparse images | PMC11136810 p. 3 and PMC12832973 p. 6 have sparse text and two buffered captions each | Inspect figures separately. No OCR or numeric cell accuracy claim. |
| Prose joins | PMC10808767 pp. 3-4 and PMC12832973 pp. 4-7 now join continuously. PMC10264675 and PMC12662462 pp. 4-5 remain continuous. | Four targeted normalized phrase pairs pass. The two repaired examples were known before this review. |

See checks.csv for chunk identifiers, gamma.csv for page scores and pilot.csv for parser section counts. The six source hashes match the pilot manifest. Ten permutations of CRLF document streams reproduced the LF seal. This simulates line endings within one runtime. An independently labeled borderless IC50 table remains unverified.
