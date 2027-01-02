# Track A1 • RC2 pilot figures

These figures document parser b42d92a. The Stage 34 replay matched the Stage 31 pilot bytes. The figures are separate, unsigned review materials.

1. Architecture shows the processing sequence. The line-ending experiment compares sealed document streams within a runtime.
2. Reading order shows PMC11136810 page 16. Among pilot pages with a detected gutter and a retained line wider than 68% of the page, this page had the most changed ranks. geometry.json contains the paper ID, page, filtered input line boxes and the output permutation from reconstruct_boxes_reading_order. Both panels use the same retained lines to isolate ordering. No manual reference order was scored.
3. Fidelity compares exact Unicode slices with emitted text. All 285 matched. For all-success samples the Wilson lower bound is n/(n+1.96²). The observed result clears 99%, while the descriptive lower bound is 98.67%. The overlapping passages come from six previously examined papers.
4. Gutter scores measure separation after filtering. The CSV preserves the original precision. Scores alone do not determine column count.

Four targeted joins passed. Sparse images and table-cell accuracy remain separate concerns. The per-paper 50 ms target remains open. These figures do not measure downstream retrieval quality.

Use SVG for vector editing and PNG for 10 by 6 inch placement at 240 dpi. Navy, blue and gold are an interpretation of the requested academic palette. Exact institutional swatches were unavailable. To regenerate in a separate copy, run python figures.py with Matplotlib and Pillow. The supplied SVGs require neither dependency. Keep PNG exports outside Git.

## Pilot evidence

See [per-paper counts](pilot.csv), [page scores](gamma.csv), [layout checks](checks.csv) and [error taxonomy](track_a1_error_taxonomy.md). The selected example illustrates rank changes after filtering. It does not evaluate the full raw PDF stream.

![Pipeline](architecture.svg)

![Reading order](order.svg)

![Span fidelity](fidelity.svg)

![Gutter scores](gutter.svg)
