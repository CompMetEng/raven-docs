# Tuned parameter defaults

The tables list the numerical defaults of RAVEN (MATLAB) and raven-toolbox (Python) with the reason for each value. The reason is a measurement in [Parameter tuning](parameter-tuning/index.md), a published method, or a convention. A row has one default when both toolboxes use the same value.

## Homology-based reconstruction

`getModelFromHomology`, `getBlast` and `getDiamond`; in Python `get_model_from_homology`, `run_blast` and `run_diamond`.

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| `strictness` | `strictness` | 1 | Requires a hit in both directions. For a distant template, 3 with an identity of 25 % gave better drafts ([study](parameter-tuning/studies/homology-cutoff-calibration.md)) |
| `minIde` | `min_identity` | 40 | Kept from RAVEN 2; suits a close template ([study](parameter-tuning/studies/homology-cutoff-calibration.md)) |
| `minLen` | `min_align_len` | 100 | 50 and 100 gave equal scores and 200 a lower one ([study](parameter-tuning/studies/homology-cutoff-calibration.md)). RAVEN 2 used 200 |
| `maxE` | `max_evalue` | 1e-30 | Kept from RAVEN 2; removes 1 to 2 % of the pairs that pass the other cut-offs |
| not an option | `evalue` of `run_blast` | 1e-4 | The cut-off of the search, far above `maxE` |
| not an option | `evalue` of `run_diamond` | 1e-3 | The default of DIAMOND |

## KEGG-based reconstruction

`getKEGGModelForOrganism`; in Python `assign_kos` and `get_kegg_model_from_sequences`.

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| `cutOff` | `cutoff` | 1e-30 | Stricter values exchange found reactions for precision ([study](parameter-tuning/studies/kegg-hmm-cutoff-calibration.md)). RAVEN 2 used 1e-50 |
| `minScoreRatioG` | `min_score_ratio_g` | 1.0 | A gene keeps its best KO, which gave better assignments than 0.9 ([study](parameter-tuning/studies/kegg-hmm-cutoff-calibration.md)). RAVEN 2 used 0.8 |
| `minScoreRatioKO` | `min_score_ratio_ko` | 0.3 | Small effect ([study](parameter-tuning/studies/kegg-hmm-cutoff-calibration.md)) |
| `keepIncomplete` | `keep_incomplete` | true | Suits a draft that is curated; 64 % of these reactions are unbalanced ([study](parameter-tuning/studies/kegg-hmm-cutoff-calibration.md#labels-of-kegg-reactions)) |
| `keepGeneral` | `keep_general` | false | These reactions combine several specific ones |
| not in RAVEN | `seq_identity` of `build_ko_hmm` | 0.9 | Recommendation of CD-HIT |

## Localisation

`predictLocalization`, `assignCompartments` and `parseScores`; in Python `predict_localization`, `assign_compartments` and the score loaders. The functions solve different problems, so the same option has a different meaning in each.

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| `transportCost` | `transport_cost` | 0.5 | Convention |
| `multiCompartmentPenalty` | `multi_compartment_penalty` | 0.5 | Convention |
| `maxTime` of `predictLocalization` | not an option | 15 min | Length of a random search; a longer search does not lower the score |
| `compartmentMap` | `compartment_map` | none | [Compartment labels of localisation scores](parameter-tuning/studies/localization-scores.md) recommends a map for each source |

## Gap-filling

`fillGaps`, `gapFillFastLP` and `gapFillMILP`; in Python `connect_blocked_reactions`, `fill_gaps_fast_lp` and `fill_gaps_milp`. [Comparison of gap-filling methods](parameter-tuning/studies/gap-filling-methods.md) compares them.

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| fixed in `fillGaps` | `threshold` | 1 | Applies to bounds that are widened by a factor of 1000, so that the medium does not decide what is blocked ([study](parameter-tuning/studies/gap-filling-methods.md)) |
| fixed in `fillGaps` | `min_flux` | 0.1 | The flux that each blocked reaction is forced to carry |
| `epsilon` | `epsilon` | 1e-4 | [Thiele et al. 2014](https://doi.org/10.1093/bioinformatics/btu321) |
| `minGrowth` | `min_growth` | 10 % of the maximum | Convention |
| `bigM` | `big_m` | 1000 | The largest bound in models of the RAVEN convention |

## ftINIT

`ftINIT`, `prepINITModel` and `scoreModel`; in Python `ftinit`, `prep_init_model` and `score_for_init`.

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| `transcrData.threshold` | `threshold` of `TranscrData` | 1 TPM | [Expression reference in ftINIT](parameter-tuning/studies/ftinit-expression-reference.md): the standard for ftINIT; RAVEN 2 used the mean over the samples |
| `noGeneScore` of `scoreModel`, fixed in `ftINIT` | `no_gene_score` | -2 | -1 and -4 changed a median of 177 and 268 reactions, against 50 between seeds at the same settings ([study](parameter-tuning/studies/ftinit-expression-reference.md)) |
| fixed in `scoreModel` | `factor`, `min_score`, `max_score` | 5, -5, 10 | Values of RAVEN without a published source |
| `series` of `getINITSteps` | `series` | `1+1` | Joins the first two of the three steps of [Gustafsson et al. 2023](https://doi.org/10.1073/pnas.2217868120); `2+1` is the procedure of the paper |
| `resolveTies` | `resolve_ties` | false | [Reproducibility of ftINIT](parameter-tuning/studies/ftinit-determinism.md) |
| `proveAbsGap` | `prove_abs_gap` | none | [Reproducibility of ftINIT](parameter-tuning/studies/ftinit-determinism.md) |
| fixed in `ftINIT` | `prod_weight` | 5 | Reward for each metabolite in the metabolomics data; without a measurement |
| fixed in `ftINIT` | `force_on`, `big_m` | 0.1, 1000 | Minimum flux of an included reaction, and the largest bound |
| `skipScaling` | `scale` | scaling on | Without it, builds with a proven gap were infeasible in raven-toolbox ([study](parameter-tuning/studies/ftinit-determinism.md#scaling-of-the-stoichiometry)) |

## Flux sampling

`randomSampling`; in Python `random_sampling`.

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| `method` | `method` | `'crhmc'` | On yeast-GEM, the largest R-hat was 1.003 for `crhmc`, 2.455 for `achr` and 3.567 for `chrr` ([Sampling methods](guide/sampling-methods.md)) |
| `nSamples` | `n_samples` | 1000 | Convention |
| `thinning` | `thinning` | 100 | Default of cobrapy, for `achr` and `chrr`; not sufficient for a genome-scale model ([study](parameter-tuning/studies/sampling-convergence-calibration.md)) |
| `nBurnin` | `warmup` | 1000 | For `chrr`; not measured |
| `nObjectives` | `n_objectives` | 2 | [Bordel et al. 2010](https://doi.org/10.1371/journal.pcbi.1000859) |
| `replaceBoundsWithInf` | `replace_max_bound` | true | Random objectives without the largest bound of the model |
| in `sampleMaxVolEllipse` | `maxiter` of `max_volume_ellipsoid` | 150 | [Zhang and Gao 2003](https://doi.org/10.1137/S1052623401397230) |

## FSEOF

`FSEOF`; in Python `fseof`. The method is that of [Choi et al. 2010](https://doi.org/10.1128/AEM.00115-10).

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| `iterations` | `n_steps` | 10 | Convention |
| `coefficient` | `max_fraction` | 0.9 | Defines the targets; a choice of the user |
| `corrThreshold` | `correlation_threshold` | 0.9 | Defines the targets; a choice of the user |

## Solver settings

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| `feasTol` | tolerance of the model | 1e-8 in RAVEN; 1e-9 in raven-toolbox for models from YAML and MAT files | Both give correct gene calls, and the 1e-7 of cobrapy does not ([study](parameter-tuning/studies/solver-tolerance.md)) |

## Model manipulation and tasks

| MATLAB | Python | Default | Basis |
|---|---|---|---|
| `removeBlockedRxns` of `removeGenes` | `blocked_reactions` of `remove_genes` | false; `'constrain'` | Both keep a reaction that lost its genes, with bounds of 0 |
| fixed in `simplifyModel` | `eps` of `constrain_reversible_reactions` | 1e-10; 1e-7 in Python | Threshold for a direction without flux |
| not an option | `close_boundaries` of `check_tasks` | false | Task lists are written for open exchange reactions. `closeModel` closes them in RAVEN |

## References

> Choi HS, Lee SY, Kim TY, Woo HM (2010). In silico identification of gene
> amplification targets for improvement of lycopene production.
> Appl Environ Microbiol 76(10):3097–3105.
> <https://doi.org/10.1128/AEM.00115-10>

> Bordel S, Ågren R, Nielsen J (2010). Sampling the solution space in
> genome-scale metabolic networks reveals transcriptional regulation in key
> enzymes. PLoS Comput Biol 6(7):e1000859.
> <https://doi.org/10.1371/journal.pcbi.1000859>

> Zhang Y, Gao L (2003). On numerical solution of the maximum volume
> ellipsoid problem. SIAM J Optim 14(1):53–76.
> <https://doi.org/10.1137/S1052623401397230>

> Gustafsson J, Anton M, Roshanzamir F, et al. (2023). Generation and
> analysis of context-specific genome-scale metabolic models derived from
> single-cell RNA-Seq data. Proc Natl Acad Sci USA 120(6):e2217868120.
> <https://doi.org/10.1073/pnas.2217868120>

> Thiele I, Vlassis N, Fleming RMT (2014). fastGapFill: efficient gap
> filling in metabolic networks. Bioinformatics 30(17):2529–2531.
> <https://doi.org/10.1093/bioinformatics/btu321>
