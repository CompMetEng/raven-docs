# Homology cut-off calibration

Homology-based reconstruction copies a reaction from a template model when the genes of the reaction have homologues in the new organism. The filters `strictness`, `minIde`, `minLen` and `maxE` of `getModelFromHomology` (Python: `strictness`, `min_identity`, `min_align_len` and `max_evalue` of `get_model_from_homology`) decide which hits count.

With the defaults, a draft from a distant template holds few of the metabolic genes of the organism. For the 84 pairs with a distant template, mutual best hits with a lower identity raised the reactions found from 0.138 to 0.255 of the curated model, and the reactions right fell from 0.511 to 0.495 of the draft. For a template that is a close relative, the two settings give equal drafts.

Nine of the ten organisms are bacteria. For *Saccharomyces cerevisiae*, the only eukaryote, with bacterial templates, the reactions right fell from 0.587 to 0.475.

## Recommended settings

| Template | `strictness` | `minIde` | `minLen` | `maxE` |
|---|---|---|---|---|
| Close relative (median identity of the best hits of 67 % or more) | 1 (default) | 40 (default) | 100 (default) | 1e-30 (default) |
| Distant bacterium (42 % or less) | 3 | 25 | 50 | 1e-10 |

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
draft = getModelFromHomology({template}, blastStructure, 'newOrganism', ...
    'strictness', 3, 'minIde', 25, 'minLen', 50, 'maxE', 1e-10);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
result = get_model_from_homology([template], hits, "newOrganism",
                                 strictness=3, min_identity=25,
                                 min_align_len=50, max_evalue=1e-10)
```
:::
::::

Mutual best hits (`strictness` 3) keep, for each gene, the best hit in both search directions. They leave out duplicated genes, which matters in genomes with large gene families.

## Comparison with curated models

Ten organisms with a curated BiGG model were rebuilt from each other, one template at a time, which gives 90 pairs. Each draft was compared with the curated model of its organism.

```{image} ../../_static/parameter-tuning/homology-light.svg
:class: only-light
:alt: Reactions found against reactions right for strictness 1 and 3 at identities from 20 to 50 %
```
```{image} ../../_static/parameter-tuning/homology-dark.svg
:class: only-dark
:alt: Reactions found against reactions right for strictness 1 and 3 at identities from 20 to 50 %
```

Each point of the figure is one identity cut-off, as the mean of the 90 pairs, with an alignment length of 100 and an E-value of 1e-30.

| Setting (`strictness`, `minIde`, `minLen`, `maxE`) | Reactions found | Reactions right | Genes found | Genes right |
|---|---|---|---|---|
| 1, 40, 100, 1e-30 (default) | 0.183 | 0.536 | 0.231 | 0.872 |
| 1, 35, 100, 1e-30 | 0.224 | 0.519 | 0.306 | 0.838 |
| 3, 25, 100, 1e-30 | 0.256 | 0.535 | 0.312 | 0.874 |
| 3, 25, 50, 1e-10 | 0.292 | 0.521 | 0.372 | 0.856 |

"Found" is the fraction of the reactions (or genes) of the curated model that the draft holds, and "right" is the fraction of the draft that the curated model holds. The F0.5 of the reactions, which weights precision twice as heavily as recall, rose by 0.085 with the last setting (95 % interval 0.075 to 0.096, resampled over the ten organisms). For the six pairs with a median identity of 67 to 89 % the change was 0.002. No pair had a median identity between 42 and 67 %, so the point at which the better setting changes is not known.

## Comparison with enzyme and KEGG annotation

Twenty-four pairs of bacteria, archaea, fungi, plants and animals were scored on gene pairs. A pair is right when both genes share a complete EC number with experimental evidence in UniProt (20 pairs with at least 15 such gene pairs), or the same KEGG Orthology (KO) group (24 pairs).

| Setting | F0.5, experimental EC | F0.5, KEGG |
|---|---|---|
| 1, 40, 100, 1e-30 (default) | 0.341 | 0.704 |
| 1, 35, 100, 1e-30 | 0.402 | 0.722 |
| 1, 30, 100, 1e-30 | 0.405 | 0.697 |
| 3, 25, 100, 1e-10 | 0.403 | 0.724 |

The rule for a change of the default was fixed before the calculation: the setting chosen without a lineage has to be better on that lineage, and the KEGG reference must not contradict it. The setting chosen on EC numbers (30 % and a bit score of 50) was worse on the KEGG reference, so the default stays. The gain of 35 % is clear for EC numbers (0.061, interval 0.030 to 0.101) and within the uncertainty for KEGG (0.018, interval -0.001 to 0.038). The gain of mutual best hits varies between lineages (EC 0.062, interval -0.008 to 0.150).

The share of right pairs rises with the identity: 36 % of the hits between 30 and 35 % identity are right by EC number, 51 % between 35 and 40 %, 71 % between 40 and 45 % and 86 % between 50 and 60 %.

## E-value and alignment length

At the defaults for identity and length, 1 to 2 % of the gene pairs fail `maxE` 1e-30, and about half of these are right. They are short proteins: an alignment of 100 residues at 40 % identity often has an E-value above 1e-30. An alignment length of 50 or 100 gave the same scores, and 200 lowered the F0.5 by 0.02 to 0.04.

## BLAST and DIAMOND

At the default filters, the F0.5 with BLAST+ and with DIAMOND (`--more-sensitive`, 500 targets) differed by at most 0.003 on both references. With the DIAMOND default of 25 targets, 7 % of the gene pairs of the KEGG reference were lost. `getDiamond` and `run_diamond` ask for 500 targets.

## Limits

- Nine of the ten organisms with a curated model are bacteria, and some of the BiGG models were built from the model of *E. coli*. *S. cerevisiae* is the only eukaryote, and only bacterial templates were used for it.
- The setting for distant templates was found on the ten organisms on which it is reported.
- A curated model is incomplete, so the fraction of right reactions is a lower bound.
- The KEGG annotation is itself derived from sequence similarity.

## Set-up

The proteomes come from UniProt with the gene names of KEGG. The searches used BLAST+ 2.17.0 and DIAMOND 2.1.17 in both directions, with an E-value of 1e-3 and up to 5000 targets for the gene pairs, and the settings of `run_blast` for the drafts. The gene pairs were filtered in the way of `get_model_from_homology`: with `strictness` 1 and 3 a pair has to pass in both directions. The drafts were built with `get_model_from_homology` of raven-toolbox `ccddaa5`. RAVEN applies the same filters. The BiGG models are iML1515, iYO844, iEK1008, iIT341, iLJ478, iJN1463, STM_v1_0, iPC815, iCN900 and iMM904. The scripts are in [`scripts/parameter_tuning/homology/`](https://github.com/CompMetEng/raven-docs/tree/develop/scripts/parameter_tuning/homology).
