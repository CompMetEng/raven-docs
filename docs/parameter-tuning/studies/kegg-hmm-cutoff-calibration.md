# KEGG HMM cut-off calibration

`getKEGGModelForOrganism` (Python `get_kegg_model_from_sequences`) searches a proteome with one hidden Markov model per KEGG Orthology (KO) group. Three cut-offs turn the hits into gene to KO assignments: `cutOff` (Python `cutoff`), `minScoreRatioG` (Python `min_score_ratio_g`) and `minScoreRatioKO` (Python `min_score_ratio_ko`).

With the default `minScoreRatioG` (Python `min_score_ratio_g`) of 1.0, a gene keeps the KO with its best score. This gave better assignments than the earlier default of 0.9 at every E-value, on 222 organisms and on 11 organisms that KEGG added after the profiles were built. The E-value cut-off exchanges found reactions for precision, and the default of 1e-30 is kept.

## Assignment by gene ratio and E-value

```{image} ../../_static/parameter-tuning/kegg-light.svg
:class: only-light
:alt: Reactions found against reactions right for score ratios 0.9 and 1.0 at E-values from 1e-10 to 1e-80
```
```{image} ../../_static/parameter-tuning/kegg-dark.svg
:class: only-dark
:alt: Reactions found against reactions right for score ratios 0.9 and 1.0 at E-values from 1e-10 to 1e-80
```

Each curve runs from an E-value of 1e-10 (right) to 1e-80 (left), and the ring marks 1e-30.

| Organisms | E-value | Ratio | Reactions found | Reactions right | Pairs found | Pairs right | Pairs right, annotated genes |
|---|---|---|---|---|---|---|---|
| In the profiles | 1e-10 | 0.9 | 0.99 | 0.72 | 0.96 | 0.47 | 0.69 |
| In the profiles | 1e-10 | 1.0 | 0.98 | 0.76 | 0.94 | 0.53 | 0.75 |
| In the profiles | 1e-30 | 0.9 | 0.98 | 0.79 | 0.94 | 0.56 | 0.76 |
| In the profiles | 1e-30 | 1.0 | 0.97 | 0.83 | 0.93 | 0.64 | 0.82 |
| In the profiles | 1e-50 | 0.9 | 0.95 | 0.83 | 0.89 | 0.64 | 0.80 |
| In the profiles | 1e-50 | 1.0 | 0.94 | 0.87 | 0.88 | 0.71 | 0.86 |
| In the profiles | 1e-70 | 0.9 | 0.87 | 0.86 | 0.80 | 0.70 | 0.84 |
| In the profiles | 1e-70 | 1.0 | 0.86 | 0.90 | 0.78 | 0.77 | 0.90 |
| New | 1e-10 | 0.9 | 1.00 | 0.54 | 0.99 | 0.23 | 0.75 |
| New | 1e-10 | 1.0 | 1.00 | 0.57 | 0.98 | 0.27 | 0.79 |
| New | 1e-30 | 0.9 | 1.00 | 0.57 | 0.98 | 0.27 | 0.79 |
| New | 1e-30 | 1.0 | 0.99 | 0.60 | 0.98 | 0.32 | 0.83 |
| New | 1e-50 | 0.9 | 0.99 | 0.60 | 0.97 | 0.30 | 0.82 |
| New | 1e-50 | 1.0 | 0.99 | 0.62 | 0.96 | 0.35 | 0.86 |
| New | 1e-70 | 0.9 | 0.96 | 0.62 | 0.94 | 0.33 | 0.84 |
| New | 1e-70 | 1.0 | 0.96 | 0.64 | 0.94 | 0.38 | 0.89 |

The table has the means over the organisms. "Found" is the fraction of the reactions (or gene to KO pairs) of the KEGG annotation that the assignment holds, and "right" is the fraction of the assignment that KEGG holds. The last column leaves out genes to which KEGG assigns no KO.

The F0.5 of the pairs rose by 0.070 (95 % interval 0.067 to 0.072) in the organisms of the profiles and by 0.051 (0.036 to 0.066) in the new organisms. Without the genes that KEGG leaves unannotated, the gains were 0.052 and 0.036. A gene with two KOs, for example a fused enzyme, keeps the better one.

## Causes of wrong assignments

With a ratio of 0.9 and an E-value of 1e-30, 44 % of the assigned pairs were not in the annotation of KEGG. In 61 % of these, KEGG has no KO for the gene, so the assignment cannot be judged. Most of the others are genes that belong to a KO without a reaction. The libraries hold the KOs with a reaction, and a protein of another family can match the closest of them.

## E-value cut-off

A stricter cut-off raised the fraction of right reactions and lowered the fraction found. The F0.5, which weights precision twice as heavily as recall, was higher at 1e-50 and 1e-70 than at 1e-30. The default of 1e-30 is kept for a draft that finds more reactions and is curated afterwards; no measurement selects it. In the comparison with ten curated models at a ratio of 0.9, the genes found fell from 75 % at 1e-30 to 70 % at 1e-50 and 63 % at 1e-70, and the right genes rose from 64 to 68 and 72 %.

## Score ratio within a KO

`minScoreRatioKO` (Python `min_score_ratio_ko`) had a small effect: from 0 to 0.5, the F0.5 at an E-value of 1e-30 and a `minScoreRatioG` (Python `min_score_ratio_g`) of 0.9 rose from 0.59 to 0.64, and the pairs found fell from 0.95 to 0.93.

## MATLAB and Python

Both toolboxes apply the same three steps with the same defaults. raven-toolbox sets the search space of `hmmsearch` to the number of profiles and RAVEN leaves it at the number of sequences, which scales the E-values. The F0.5 differed by 0.001 on average.

## Labels of KEGG reactions

The options `keepSpontaneous`, `keepUndefinedStoich`, `keepIncomplete` and `keepGeneral` (Python `keep_spontaneous`, `keep_undefined_stoich`, `keep_incomplete` and `keep_general`) select reactions by their label in KEGG.

| Option (default) | Reactions | With a KO | Balanced (%) | Unbalanced (%) | Not testable (%) |
|---|---|---|---|---|---|
| `keepSpontaneous` (Python `keep_spontaneous`) (true) | 169 | 18 | 89 | 4 | 7 |
| `keepUndefinedStoich` (Python `keep_undefined_stoich`) (true) | 65 | 42 | 20 | 9 | 71 |
| `keepIncomplete` (Python `keep_incomplete`) (true) | 673 | 180 | 27 | 64 | 10 |
| `keepGeneral` (Python `keep_general`) (false) | 234 | 84 | 22 | 1 | 77 |
| No label | 11379 | 7074 | 70 | 3 | 27 |

The balance was calculated for all elements except hydrogen from the InChI strings of the reference model. A reaction with a metabolite without a defined formula cannot be checked. Reactions labelled as incomplete are kept by default. Set `keepIncomplete` (Python `keep_incomplete`) to false before flux calculations with a draft, because unbalanced reactions can produce mass.

## Limits

- The KEGG annotation is itself derived from sequence similarity, so the scores measure agreement with KEGG.
- The profiles contain sequences of the 222 organisms, so the fractions found are upper bounds. Nine of the 11 new organisms are plants, whose genomes hold many genes without a KO.

## Set-up

The libraries are those of KEGG 120 (2724 profiles for eukaryotes, 4246 for prokaryotes). The 222 organisms are up to three random organisms from each of 92 taxonomic groups of KEGG, with proteins from UniProt that have a KEGG gene name. The 11 new organisms were in KEGG in December 2026 and not in release 120, with proteins from NCBI. The searches used HMMER 3.4. The scripts are in [`scripts/parameter_tuning/kegg/`](https://github.com/CompMetEng/raven-docs/tree/develop/scripts/parameter_tuning/kegg).
