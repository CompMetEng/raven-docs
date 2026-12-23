# Defaults and evidence

The tables have the numerical defaults of RAVEN (MATLAB) and raven-toolbox (Python) with the reason for each value: a measurement, a published method or a convention. The studies below a table have the measurements and their limits.

## Homology-based reconstruction

`getModelFromHomology` (Python `get_model_from_homology`) and the searches `getBlast` and `getDiamond` (Python `run_blast` and `run_diamond`). [Homology-based reconstruction](../guide/homology.md) describes the calls.

| Setting | Default | Basis |
|---|---|---|
| `preferredOrder` (Python `preferred_order`) | the order of the templates in the call | A gene gives reactions from one template. With all templates combined (`'all'`), half as large a fraction of the reactions was right |
| `strictness` | 1 | Requires a hit in both directions. For a distant bacterial template, 3 with an identity of 25 % found more reactions; for eukaryotes it was not better |
| `minIde` (Python `min_identity`) | 40 | Kept from RAVEN 2; suits a close template |
| `minLen` (Python `min_align_len`) | 100 | 50 and 100 gave equal scores and 200 a lower one. RAVEN 2 used 200 |
| `maxE` (Python `max_evalue`) | 1e-30 | Kept from RAVEN 2; removes 1 to 2 % of the pairs that pass the other cut-offs |
| E-value of the BLAST search (Python: `evalue` of `run_blast`) | 1e-4 | Far above `maxE` (Python `max_evalue`) |
| E-value of the DIAMOND search (Python: `evalue` of `run_diamond`) | 1e-3 | The default of DIAMOND |

Studies:

- [Homology cut-off calibration](studies/homology-cutoff-calibration.md): mutual best hits with a lower identity suit a distant bacterial template, and the defaults suit a close relative and eukaryotes.
- [Sources of a draft model](studies/draft-sources.md): KEGG and one close template together found 84 % of the metabolic genes, and one close template alone 45 %.

## KEGG-based reconstruction

`getKEGGModelForOrganism` (Python `get_kegg_model_from_sequences`). [KEGG-based reconstruction](../guide/kegg.md) describes the calls.

| Setting | Default | Basis |
|---|---|---|
| `cutOff` (Python `cutoff`) | 1e-30 | A choice for a draft that finds more reactions and is curated afterwards. RAVEN 2 used 1e-50 |
| `minScoreRatioG` (Python `min_score_ratio_g`) | 1.0 | A gene keeps its best KO, which gave better assignments than 0.9. RAVEN 2 used 0.8 |
| `minScoreRatioKO` (Python `min_score_ratio_ko`) | 0.3 | Small effect |
| `keepIncomplete` (Python `keep_incomplete`) | true | Suits a draft that is curated; 64 % of these reactions are unbalanced |
| `keepGeneral` (Python `keep_general`) | false | These reactions combine several specific ones |
| identity for the KO profiles (Python: `seq_identity` of `build_ko_hmm`) | 0.9 | Recommendation of CD-HIT |

Study: [KEGG HMM cut-off calibration](studies/kegg-hmm-cutoff-calibration.md): on 222 organisms, 83 % of the reactions of a draft were in the KEGG annotation.

## Localisation

`predictLocalization` and `assignCompartments` (Python `predict_localization` and `assign_compartments`). The functions solve different problems, so the same setting has a different meaning in each.

| Setting | Default | Basis |
|---|---|---|
| `transportCost` (Python `transport_cost`) | 0.5 | Convention, not tested |
| `multiCompartmentPenalty` (Python `multi_compartment_penalty`) | 0.5 | Convention, not tested |
| `maxTime` of `predictLocalization` in MATLAB | 15 min | Length of a random search; a longer search never gives a lower score |
| `compartmentMap` (Python `compartment_map`) | none | Depends on the source of the scores |

Study: [Compartment labels of localisation scores](studies/localization-scores.md): the label "cytoplasm" of the COMPARTMENTS database ties proteins of organelles with the cytosol.

## Gap-filling

[Gap-filling](../guide/gap-filling.md) describes the functions.

| Setting | Default | Basis |
|---|---|---|
| cut-off for a blocked reaction in `fillGaps` (Python `connect_blocked_reactions`) | 1 | Applies to bounds that are widened by a factor of 1000, so that the medium does not decide what is blocked |
| forced flux in `fillGaps` (Python `connect_blocked_reactions`) | 0.1 | Not tested |
| `epsilon` of `gapFillFastLP` (Python `fill_gaps_fast_lp`) | 1e-4 | [Thiele et al. 2014](https://doi.org/10.1093/bioinformatics/btu321). It is also the cut-off for a blocked reaction, and the bounds are not widened there, so a working reaction with a smaller flux counts as blocked. Not varied |
| `minGrowth` (Python `min_growth`) of `gapFillMILP` (Python `fill_gaps_milp`) | 10 % of the maximum | Convention |
| `bigM` (Python `big_m`) | 1000 | The largest bound in models of the RAVEN convention |
| `rxnScores` (Python `scores`) | equal | The right ratio depends on the evidence for each reaction |

Study: [Comparison of gap-filling methods](studies/gap-filling-methods.md): each method has another aim, which is few additions, all blocked reactions, or growth.

## ftINIT

`ftINIT`, `prepINITModel` and `getINITSteps` (Python `ftinit`, `prep_init_model` and `get_init_steps`). [Context-specific models with ftINIT](../guide/init.md) describes the calls.

| Setting | Default | Basis |
|---|---|---|
| `threshold` of `transcrData` (Python `TranscrData`) | 1 | Convention of ftINIT, for levels in TPM. The data did not distinguish it from 5 TPM. RAVEN 2 used the mean over the samples |
| score of a reaction without genes (Python: `no_gene_score`) | -2 | Value of RAVEN. A score of -1 changed a median of 177 reactions and -4 changed 268, against 50 between seeds at the same settings |
| factor and limits of the gene score (Python: `factor`, `min_score` and `max_score`) | 5, -5 and 10 | Values of RAVEN without a published source. The available data do not distinguish other values |
| scores of isozymes and complexes | maximum and minimum | The available data do not distinguish other values |
| `series` | `1+1` | Joins the first two of the three steps of [Gustafsson et al. 2023](https://doi.org/10.1073/pnas.2217868120); `2+1` is the procedure of the paper |
| `resolveTies` (Python `resolve_ties`) | false | Selects one of several models with the same score, which is not more correct than the others |
| `proveAbsGap` (Python `prove_abs_gap`) | none | With the tie-break, it made builds more alike in raven-toolbox and not in RAVEN |
| reward for a measured metabolite (Python: `prod_weight`) | 5 | Not tested. A test has to construct the measured metabolites, so its best value follows from the test |
| smallest flux of an included reaction (Python: `force_on`) | 0.1 | Not tested |
| largest bound (Python: `big_m`) | 1000 | The largest bound in models of the RAVEN convention |
| `skipScaling` (Python `scale`) | scaling on | [Without it](studies/ftinit-determinism.md#scaling-of-the-stoichiometry), builds with a proven gap were infeasible in raven-toolbox |

Studies:

- [Expression reference in ftINIT](studies/ftinit-expression-reference.md): with one threshold for all genes, a model does not depend on the other samples in the table.
- [Reproducibility of ftINIT](studies/ftinit-determinism.md): two builds of one cell line differ by about 100 to 150 reactions. HiGHS and GLPK build models of Human-GEM without a Gurobi licence.

## Flux sampling

`randomSampling` (Python `random_sampling`). [Random sampling](../guide/sampling.md) describes the calls.

| Setting | Default | Basis |
|---|---|---|
| `method` | `crhmc` | Independent runs agreed on five models. `achr` and, at a thinning of 1000, `chrr` agreed on *E. coli* core, and neither on a genome-scale model |
| `nSamples` (Python `n_samples`) | 1000 | Convention |
| `thinning` | 1000 for `achr`, 100 for `chrr` | For `achr`, more independent samples than with the 100 of cobrapy; not sufficient for a genome-scale model. The 100 for `chrr` is a convention: on *E. coli* core, 91 % of the reactions had an R-hat below 1.01, and 100 % at 1000 |
| `maxTime` of `sampleCRHMC` (Python `max_time` of `sample_crhmc`) | 8 hours | In MATLAB, runs of 4 hours agreed on ecYeastGEM and Human-GEM, runs of 1 hour not on all reactions. The function warns when it stops at the limit |
| `minFluxWidth` of `sampleCRHMC` (Python `min_flux_width`) | 1e-6 | Same distributions of ecYeastGEM from 1e-7 to 1e-4 |
| `nBurnin` (Python `warmup`) | 1000 | For `chrr`; not tested |
| `nObjectives` (Python `n_objectives`) | 2 | [Bordel et al. 2010](https://doi.org/10.1371/journal.pcbi.1000859) |
| `replaceBoundsWithInf` (Python `replace_max_bound`) | true | [Without it](studies/analysis-functions.md#random-objectives), up to 100 % of the samples had a loop |
| iterations of the ellipsoid (Python: `maxiter` of `max_volume_ellipsoid`) | 150 | [Zhang and Gao 2003](https://doi.org/10.1137/S1052623401397230) |

Study: [Flux sampling convergence and settings](studies/sampling-convergence-calibration.md): the agreement of independent runs with three methods on five models.

## FSEOF

`FSEOF` (Python `fseof`), after [Choi et al. 2010](https://doi.org/10.1128/AEM.00115-10).

| Setting | Default | Basis |
|---|---|---|
| `iterations` (Python `n_steps`) | 10 | At least 98 % of the targets are those of 50 levels |
| `coefficient` (Python `max_fraction`) | 0.9 | Defines the targets; a choice of the user |
| `corrThreshold` (Python `correlation_threshold`) | 0.9 | Defines the targets; a choice of the user |

## Other analysis functions

| Setting | Default | Basis |
|---|---|---|
| `minGrowth` of `runSimpleOptKnock` (RAVEN only) | 0.05 per hour | The best design was the same with 5, 10 and 20 % of the maximal growth |
| `cutOff` of `haveFlux` | 1e-6 | No working reaction was called blocked in five models |
| time step of `runDynamicFBA` (RAVEN only) | none | 2 % of the doubling time gives an error below 1 % of the doubling time |

Study: [Settings of the analysis functions](studies/analysis-functions.md): FSEOF, OptKnock, dynamic FBA, blocked reactions and random objectives.

## Solver tolerance

| Setting | Default | Basis |
|---|---|---|
| `feasTol` in RAVEN | 1e-8 | Correct gene calls. A value of 1e-9 stops GLPK on yeast-GEM in RAVEN |
| `tolerance` of a model with raven-toolbox | 1e-9 | Correct gene calls. The 1e-7 of cobrapy gave wrong ones |

Study: [Solver tolerance](studies/solver-tolerance.md): a tolerance of 1e-8 or tighter is needed for correct gene calls.

## Model manipulation, tasks and biomass

| Setting | Default | Basis |
|---|---|---|
| reaction that lost its genes, in `removeGenes` (Python `remove_genes`) | kept with bounds of 0 | `removeBlockedRxns` (Python `blocked_reactions`) removes it |
| limit for a direction without flux in `simplifyModel` (Python `constrain_reversible_reactions`) | 1e-10 in RAVEN, 1e-7 in raven-toolbox | Not tested |
| boundaries in `check_tasks` of raven-toolbox (`close_boundaries`) | open | Task lists are written for open exchange reactions. `closeModel` closes them in RAVEN |
| order of the metabolic tasks | as in the list | An order does not transfer to another task list |
| fit of GAM and NGAM | none | The available data have too few independent studies |
| width of measured flux bounds | none | It follows from the error of the measurement |

```{toctree}
:hidden:
:caption: Draft reconstruction

studies/homology-cutoff-calibration
studies/draft-sources
studies/kegg-hmm-cutoff-calibration
studies/localization-scores
```

```{toctree}
:hidden:
:caption: Gap-filling

studies/gap-filling-methods
```

```{toctree}
:hidden:
:caption: Context-specific models (ftINIT)

studies/ftinit-expression-reference
studies/ftinit-determinism
```

```{toctree}
:hidden:
:caption: Simulation

studies/solver-tolerance
studies/sampling-convergence-calibration
studies/analysis-functions
```
