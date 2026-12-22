# Parameter tuning

The defaults and settings of RAVEN (MATLAB) and raven-toolbox (Python) were tested on real models and data. Each study gives a recommendation, the measurement and its limits. [Tuned parameter defaults](../tuned-parameters.md) lists the values.

## Draft reconstruction

| Page | Result |
|---|---|
| [Homology cut-off calibration](studies/homology-cutoff-calibration.md) | With a distant bacterial template, mutual best hits with an identity of 25 % find more reactions than the default at a similar precision |
| [Sources of a draft model](studies/draft-sources.md) | KEGG and one close template together find 84 % of the metabolic genes, and two more templates add 1 % |
| [KEGG HMM cut-off calibration](studies/kegg-hmm-cutoff-calibration.md) | One KO per gene (`minScoreRatioG` 1.0, the default) gives better assignments than a ratio of 0.9 |
| [Compartment labels of localisation scores](studies/localization-scores.md) | The label "cytoplasm" of COMPARTMENTS ties organelle genes with the cytosol |

## Gap-filling

| Page | Result |
|---|---|
| [Comparison of gap-filling methods](studies/gap-filling-methods.md) | Each method has another aim: few additions, all blocked reactions, or growth |

## Context-specific models (ftINIT)

| Page | Result |
|---|---|
| [Expression reference in ftINIT](studies/ftinit-expression-reference.md) | With the default of 1 TPM, a model does not depend on the other samples in the table |
| [Reproducibility of ftINIT](studies/ftinit-determinism.md) | Two builds differ by about 100 to 150 reactions, in each toolbox and between them |
| [ftINIT with the free solvers](studies/init-solver-benchmark.md) | HiGHS and GLPK build models of Human-GEM without a Gurobi licence |

## Simulation

| Page | Result |
|---|---|
| [Solver tolerance](studies/solver-tolerance.md) | A tolerance of 1e-8 or tighter is needed for correct gene calls |
| [Flux sampling convergence and settings](studies/sampling-convergence-calibration.md) | Convergence of the samplers on a small and a genome-scale model |

## Evaluation of a default

- The rule that decides about a default is written before the calculation.
- Data that selected a value do not judge it: the value is tested on other organisms, cell lines or models.
- The unit of replication is the organism, cell line or model, not the seed.
- The scale of an effect is given by a reference, for example the difference between two seeds or between two cell lines.
- A result that holds in one toolbox is checked in the other when the algorithm, the solver interface or the random numbers differ.

## Settings without a study

| Setting | Reason |
|---|---|
| `prodWeight` (`prod_weight`) | A test has to construct the detected metabolites, so its best value follows from the test |
| Score limits and factor of ftINIT, isozyme and complex scoring | No available data distinguish the values |
| Big-M values, minimum flux and coefficient limit of ftINIT | Fixed by the bounds of the model ([scaling](studies/ftinit-determinism.md#scaling-of-the-stoichiometry)) |
| `epsilon` of the LP gap-filling | It scales the solution, and it is the cut-off for a blocked reaction. The bounds are not widened in this method, so a working reaction with a flux below `epsilon` counts as blocked. The value was not varied |
| Costs of candidate reactions in gap-filling | The right ratio depends on the evidence for each reaction |
| Order of the metabolic tasks | An order does not transfer to another task list |
| Transport cost and compartment penalty | They have different meanings in the four localisation functions |
| Search time of `predictLocalization` | A longer search never gives a lower score |
| GAM and NGAM fit | The available data have too few independent studies |
| Width of measured flux bounds | It follows from the error of the measurement |

```{toctree}
:hidden:

../tuned-parameters
```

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
studies/init-solver-benchmark
```

```{toctree}
:hidden:
:caption: Simulation

studies/solver-tolerance
studies/sampling-convergence-calibration

```
