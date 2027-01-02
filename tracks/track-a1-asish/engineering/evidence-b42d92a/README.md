# A1 release candidate 1.0.0-rc.2

The private review checkout matched the five changed files at `b42d92a5726f7aa8b0ea933bacbbd7c541532751` after line-ending normalization. The review preceded the commit. The test log summary is reproduced in pytest.txt. Raw logs and article text remain private.

Three warm passes with seed 2026 produced 285 exact pilot slices (median 40.343 ms, 5/6 below 50 ms) and 2,361 exact slices overall (median 49.810 ms, 22/44 below 50 ms and 44/44 below 500 ms). These are previously examined papers. Slice equality measures consistency with the canonical text. It cannot establish extraction completeness.

The separate four-pass paired run alternated execution order and included PDF hashing. Its medians were 51.499 ms for RC1 and 51.451 ms for the layout trial. The trial was faster on 18/44 papers. The 50 ms target was not consistently met. The change addresses prose continuity. Rebuild downstream fixtures before switching corpus versions.
