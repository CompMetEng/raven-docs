# Sources of a draft model

A draft can start from template models, from KEGG, or from both. The sources were compared on ten organisms with a curated BiGG model, with the default settings of raven-toolbox. The measure is the fraction of the metabolic genes of the curated model that the draft holds.

KEGG and one close template together found 84 % of the genes, and KEGG with three templates 85 %. These two rows are the union of the genes of the drafts, not a combined model. Several templates found more genes than one. They are used in the order in which they are given, so the closest organism comes first.

```{image} ../../_static/parameter-tuning/draft-sources-light.svg
:class: only-light
:alt: Genes of the curated model found with each source
```
```{image} ../../_static/parameter-tuning/draft-sources-dark.svg
:class: only-dark
:alt: Genes of the curated model found with each source
```

| Source | Genes in the draft | Genes found | Genes right |
|---|---|---|---|
| One template, most distant | 79 | 0.08 | 0.93 |
| One template, closest | 550 | 0.45 | 0.87 |
| Three templates, preferred order | 666 | 0.54 | 0.82 |
| Nine templates, preferred order | 729 | 0.58 | 0.80 |
| KEGG from the proteome | 1093 | 0.75 | 0.64 |
| Closest template and KEGG | 1219 | 0.84 | 0.65 |
| Three templates and KEGG | 1256 | 0.85 | 0.64 |

Right genes are the fraction of the genes of the draft that are in the curated model. A curated model leaves out genes, so the value is a lower bound.

## Several templates

By default, a gene gives reactions from one template, the first one that has a homologue. `preferredOrder` (Python `preferred_order`) sets another order than that of the templates in the call. With the value `'all'`, each template contributes its own copy of a reaction, and the copies get different identifiers. With three templates, 0.28 of the reactions of the draft were then in the curated model under their identifier, against 0.57 with an order. The closest template came first in this test.

## Distance of the template

The closest template gave 72 to 90 % of the genes when it was a relative of the same family (three organisms) and 13 to 49 % otherwise (seven organisms). KEGG gave 69 to 81 % in all ten organisms.

## Limits

- One organism is a eukaryote (*S. cerevisiae*, with bacterial templates), and nine are bacteria.
- The KEGG libraries contain sequences of all ten organisms, so the result for KEGG is an upper bound for a new organism. [KEGG HMM cut-off calibration](kegg-hmm-cutoff-calibration.md) has results for organisms outside the libraries.
- Reactions of KEGG and BiGG have different identifiers, so the drafts with KEGG were compared on genes.

## Set-up

The organisms and the searches are those of the [Homology cut-off calibration](homology-cutoff-calibration.md). The closest template is the one with the highest median identity of the best hits. The KEGG drafts use `assign_kos` with the libraries of KEGG 120. RAVEN applies the same steps in `getModelFromHomology` and `getKEGGModelForOrganism`; the comparison was not repeated there.
