# Pilot order comparison

Pages compare unfiltered PDF line text with the same lines sorted. Gamma uses the production filtered lines. The paired parser runs vary only the ordering function, with downstream processing retained. Sections are parser labels. Fidelity measures exact slices within each variant. Wilson bounds are nominal because overlapping chunks are dependent. Vector artwork uses 1680 by 960 units at 7 by 4 inches.

## Replay

From the repository root run `python -X utf8 tracks/track-a1-asish/engineering/layout-pilot/layout.py <papers> <new-output-directory>`. Keep the PDF inputs and replay directory outside Git. Compare pages.csv, metrics.csv and order.svg. This archived README adds reproduction notes to the generated text.

At parser commit f97d94c, sorting changed 67 of 75 page sequences. Both variants reproduced 279/279 canonical slices with a nominal Wilson lower bound of 98.64%. The pilot alone does not establish a 99% lower bound. No human reading-order labels were used.
