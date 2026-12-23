# Flux sampling convergence and settings

`randomSampling` (Python `random_sampling`) draws flux vectors from the flux space of a model. A result can be reported when independent runs agree. The default method, `crhmc`, reached this agreement on five models of 95 to 12677 reactions. The methods `achr` and `chrr` reached it for *E. coli* core, `chrr` only at a thinning of 1000, and for none of the genome-scale models on which they were run, also at 10 times their default thinning.

:::{admonition} Method for genome-scale models
:class: tip

Use `crhmc`. ecYeastGEM and Human-GEM need several hours per run. `sampleCRHMC` (Python `sample_crhmc`) stops after 8 hours at the default `maxTime` (Python `max_time`), returns the samples drawn so far, and gives a warning with the number of effective samples.
:::

## Agreement of independent runs

Each setting was run with four seeds and 1000 samples per run. The values are for MATLAB / Python.

| Model | Method | R-hat below 1.01 (%) | R-hat below 1.05 (%) | Difference between two runs, 99th percentile | Independent samples of 1000, median |
|---|---|---|---|---|---|
| *E. coli* core | `crhmc` | 100 / 100 | 100 / 100 | 0.08 / 0.08 | 957 / 970 |
| *E. coli* core | `achr`, thinning 100 | 89 / 79 | 100 / 100 | 0.16 / 0.17 | 374 / 480 |
| *E. coli* core | `achr`, thinning 1000 (default) | 100 / 100 | 100 / 100 | 0.08 / 0.09 | 899 / 914 |
| *E. coli* core | `achr`, thinning 10000 | 100 / 100 | 100 / 100 | 0.06 / 0.06 | 923 / 931 |
| *E. coli* core | `chrr`, thinning 100 (default) | 91 / not run | 100 / not run | 0.19 / not run | 211 / not run |
| *E. coli* core | `chrr`, thinning 1000 | 100 / one run | 100 / one run | 0.09 / one run | 873 / one run |
| iML1515 | `crhmc` | 100 / 100 | 100 / 100 | 0.09 / 0.08 | 929 / 926 |
| iML1515 | `achr`, thinning 100 | 3 / 14 | 40 / 59 | 2.27 / 2.44 | 23 / 31 |
| iML1515 | `achr`, thinning 1000 (default) | 59 / 66 | 80 / 83 | 1.19 / 1.52 | 138 / 216 |
| iML1515 | `achr`, thinning 10000 | 84 / 85 | 89 / 92 | 0.94 / 0.94 | 753 / 832 |
| yeast-GEM | `crhmc` | 100 / 100 | 100 / 100 | 0.08 / 0.08 | 926 / 930 |
| yeast-GEM | `achr`, thinning 100 | 3 / 2 | 20 / 26 | 4.20 / 3.79 | 14 / 18 |
| yeast-GEM | `achr`, thinning 1000 (default) | 31 / 48 | 68 / 73 | 2.53 / 1.97 | 61 / 96 |
| yeast-GEM | `achr`, thinning 10000 | 72 / 73 | 79 / 79 | 1.40 / 1.63 | 346 / 510 |
| yeast-GEM | `chrr`, thinning 100 (default) | 0 / not run | 0 / not run | 4.59 / not run | 6 / not run |
| yeast-GEM | `chrr`, thinning 1000 | 0 / not run | 4 / not run | 2.52 / not run | 8 / not run |
| ecYeastGEM | `crhmc` | 97 / 100 | 100 / 100 | 0.22 / 0.11 | 129 / 564 |
| ecYeastGEM | `achr`, thinning 100 | 0 / 25 | 3 / 39 | 6.77 / 5.05 | 8 / 53 |
| ecYeastGEM | `achr`, thinning 1000 (default) | 10 / 48 | 46 / 60 | 4.88 / 4.73 | 26 / 258 |
| ecYeastGEM | `achr`, thinning 10000 | 54 / 51 | 66 / 61 | 1.93 / 2.12 | 167 / 535 |
| Human-GEM 2.2.0 | `crhmc` | 83 / 98 | 100 / 100 | 0.31 / 0.20 | 88 / 151 |
| Human-GEM 2.2.0 | `achr`, thinning 100 | 0 / 1 | 0 / 8 | 9.46 / 2.37 | 8 / 11 |
| Human-GEM 2.2.0 | `achr`, thinning 1000 (default) | 2 / 9 | 28 / 40 | 5.33 / 1.72 | 16 / 25 |
| Human-GEM 2.2.0 | `achr`, thinning 10000 | 36 / 47 | 53 / 70 | 2.47 / 0.70 | 40 / 82 |

- R-hat compares the variation between the runs with the variation within them. It is 1 when the runs agree. The columns have the percentage of the compared reactions below the limit.
- The difference between two runs is the absolute Z of `getFluxZ` (Python `get_flux_z`): the difference between the two means divided by the square root of the sum of the two variances. Two runs of the same model should give 0. The value is the 99th percentile over the reactions and pairs of runs.
- Consecutive samples of one run are correlated. The last column has the median number of independent samples with the same information.
- The runs of `crhmc` on ecYeastGEM and Human-GEM stopped at a limit of 1 hour with fewer than 1000 samples. In MATLAB, all reactions had an R-hat below 1.01 after 4 hours ([Time limit](#time-limit)).

When two conditions are compared, a difference can come from the sampler alone. With `achr` at the default thinning, the 99th percentile of the Z between two runs of yeast-GEM was 2.5 in RAVEN and 2.0 in raven-toolbox. With `crhmc` it was 0.08.

## Comparison with a reference

Eight runs of `crhmc`, with up to 4000 samples each, were combined as a reference for each model. A setting was judged by the 5th, 50th and 95th percentile of each flux, relative to the possible flux range of the reaction.

- The runs of `crhmc` were within the difference between single reference runs for 97 to 99.8 % of the reactions, over the five models and both toolboxes.
- `achr` was within it for 69 to 93 % of the reactions of the genome-scale models. For 5 % of the reactions of yeast-GEM, ecYeastGEM and Human-GEM, a percentile was off by more than 20 % of the flux range, also at a thinning of 10000.
- `crhmc`, `achr` and `chrr` gave the same distributions for *E. coli* core, where all three converge.

The median growth rates of `crhmc` and `achr` differed by less than 0.1 % on every model, because the models were sampled at 90 % or more of the maximal growth. A correct growth rate does not show that a sample has converged.

## Time limit

`crhmc` stops when it has `nSamples` effective samples or at the time limit. The runs in the table had a limit of 1 hour and the reference runs a limit of 4 hours. The number of samples in this time depends on the computer and the number of cores. The runs used 1 to 3 cores in MATLAB and 3 to 4 in Python, calculated as processor time divided by elapsed time.

| Model | Samples in 1 hour, MATLAB | Samples in 1 hour, Python | Samples in 4 hours, MATLAB | R-hat below 1.01 after 4 hours, MATLAB |
|---|---|---|---|---|
| ecYeastGEM | 115 to 184 | 557 to 676 | 906 to 1297 | 100 % of the reactions |
| Human-GEM 2.2.0 | 42 to 145 | 134 to 207 | 406 to 1272 | 100 % of the reactions |

All these runs stopped at the limit. With *E. coli* core, iML1515 and yeast-GEM, every run reached 1000 effective samples before the limit. The limit applies to the sampler; the calculation of the flux ranges before it takes additional time. The default of 8 hours is twice the limit that gave converged samples in MATLAB. Runs of 8 hours, and runs of 4 hours in Python, were not made.

## Reactions with a very narrow flux range

`crhmc` fixes reactions whose flux range is below `minFluxWidth` (Python `min_flux_width`, default 1e-6), as long as the flux range of the other reactions stays the same. With 1e-6, 1e-5 and 1e-4, the distributions of ecYeastGEM did not differ from those with 1e-7 by more than single runs differ. On yeast-GEM, the three values gave identical samples, so that model does not test the choice between them. The same holds for a `solverThreshold` of 1e-2 against the default of 1e-1 on ecYeastGEM. Both defaults are kept.

In an earlier test on yeast-GEM, 17 narrow reactions were coupled to 170 wider ones, among them growth. `crhmc` leaves such reactions free. With the 17 reactions fixed, growth was sampled as 0.

## MATLAB and Python

`crhmc` uses the same algorithm in both toolboxes. No reaction had a different distribution in the five models, at a false discovery rate of 5 %. `achr` differs: RAVEN has its own implementation and raven-toolbox uses the one of cobrapy. Both failed to converge on the same models.

## Earlier measurements

An earlier benchmark in MATLAB used one core per run and included a small model and a context-specific model. The limit was 2 hours for yeast-GEM and 4 hours for the last two models.

| Model | Reactions | Largest R-hat, `crhmc` | Largest R-hat, `achr` | Largest R-hat, `chrr` |
|---|---|---|---|---|
| Small yeast model | 53 | 1.0003 | 1.0001 | 1.0001 |
| yeast-GEM | 4105 | 1.003 | 2.455 | 3.567 |
| GBM_1p1, made with `ftINIT` from Human-GEM | 7261 | 1.005 | 3.178 | no samples in time |
| ecYeastGEM | 8010 | 1.017 | 10.209 | no samples in time |

Shorter runs of `achr` in raven-toolbox, with 300 samples and a thinning of 100 on yeast-GEM, had an R-hat above 1.1 for 50.7 % of the reactions. Consecutive samples had a mean correlation of 0.65 to 0.94, depending on the seed. Moving the same number of steps from the samples to the thinning changed the percentage to 50.5 %.

A variant of `crhmc` that checks the reversibility of each step ([Noble et al. 2023](https://arxiv.org/abs/2210.11925)), in the code of its authors, returned at most 327 samples of yeast-GEM in 2 hours, with a largest R-hat of 1.1 or more. It was not added.

## Limits

- Convergence was judged on up to 1500 random reactions per model with a flux range of at least 1e-4.
- Agreement of runs with one method does not exclude an error that all runs share. Only the small models have a check by other methods.
- `chrr` was not run on iML1515, ecYeastGEM and Human-GEM in the new comparison. In Python, it had one run on *E. coli* core.
- Run times were not compared.

## Set-up

*E. coli* core, iML1515, yeast-GEM, ecYeastGEM and Human-GEM 2.2.0 with a glucose uptake of 10 mmol/gDW/h or Ham's medium, and growth of at least 90 % of the maximum. RAVEN `afd962d` and raven-toolbox `ccddaa5` with Gurobi. R-hat was calculated on split runs. The scripts are in [`scripts/parameter_tuning/sampling/`](https://github.com/CompMetEng/raven-docs/tree/develop/scripts/parameter_tuning/sampling).
