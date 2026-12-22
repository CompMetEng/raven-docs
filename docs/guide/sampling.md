# Random sampling

Flux variability gives the extremes that a reaction can reach. Sampling draws many flux vectors from the feasible space and gives the distribution between the extremes, which is how the vectors are spread. A range of 0 to 10 does not show whether the flux is mostly 0, mostly 10 or evenly spread, and a sample does.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `randomSampling` | `random_sampling` | sample the flux space |
| `sampleACHR` | `random_sampling` (`method='achr'`) | hit-and-run Markov chain Monte Carlo (MCMC) |
| `sampleCHRR` | `random_sampling` (`method='chrr'`) | hit-and-run with rounding, for thin polytopes |
| `sampleCRHMC` | `sample_crhmc`, `random_sampling` (`method='crhmc'`) | constrained Riemannian Hamiltonian Monte Carlo (CRHMC), for large and enzyme-constrained models; the default method, which is replaced by ACHR with a warning if the compiled solver is not available |
| no equivalent | `find_good_reactions` | reactions usable as random objectives |
| `getAllowedBounds` | `flux_variability_analysis` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | the ranges that sampling fills in |

## Setup

The model is the glucose-limited `smallYeast.yml` of [Flux variability](fva.md), so the two pages can be compared.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('smallYeast.yml');
model = setParam(model, 'ub', {'glcIN', 'o2IN'}, [1 1000]);
model = setParam(model, 'obj', 'biomassOUT', 1);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import cobra
from raven_toolbox.io import read_yaml_model

cobra.Configuration().processes = 1

model = read_yaml_model("smallYeast.yml")
model.reactions.get_by_id("glcIN").upper_bound = 1.0
model.reactions.get_by_id("o2IN").upper_bound = 1000.0
model.objective = "biomassOUT"
```
:::
::::

## First sample

Both toolboxes take a `seed`. A seed is set in every run, because a chain without a seed differs in every run and a result cannot be reproduced.

A seed does not guarantee identical numbers. The `achr` sampler starts from warmup points that come from LPs, two per reaction. A different solver, solver version or platform returns different warmup vertices, and so does a solve of the same model before the sampling when GLPK is used, because it leaves a different starting basis. The same seed then explores the same distribution along a different chain. With seed 1, MATLAB gives a sampled minimum of `FRDS2` of 18.8 with GLPK and of 4.5 with Gurobi. The sampled values in the examples are printed with few decimals, because the distribution is the result and the single draws are not.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
solutions = randomSampling(model, 200, 'method', 'achr', 'seed', 1);
fprintf('%d reactions x %d samples\n', size(solutions, 1), size(solutions, 2));
```

```text
53 reactions x 200 samples
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.analysis import random_sampling

result = random_sampling(model, 200, method="achr", seed=1)
print(f"{result.samples.shape[0]} samples x {result.samples.shape[1]} reactions")
print(f"method: {result.method}")
```

```text
200 samples x 53 reactions
method: achr
```
:::
::::

:::{admonition} Transposed layouts
:class: warning

RAVEN returns reactions by samples. raven-toolbox returns a DataFrame of samples by reactions, which is the layout of `cobra.sampling`. Every mean, histogram and correlation must use the correct axis, because a wrong axis raises no error and gives other numbers than intended.
:::

## Distribution and range

[Flux variability](fva.md) showed that `FRDS2` and `SDH` have the widest range in this model, 1000 units, and that all of it comes from a thermodynamically infeasible cycle. Sampling does not remove the cycle and shows the share of the space that it occupies.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
idx = getIndexes(model, {'FRDS2', 'biomassOUT'}, 'rxns');
fprintf('FRDS2  sampled %.0f to %.0f\n', ...
    min(solutions(idx(1), :)), max(solutions(idx(1), :)));
fprintf('growth sampled %.2f to %.2f, mean %.2f\n', ...
    min(solutions(idx(2), :)), max(solutions(idx(2), :)), mean(solutions(idx(2), :)));
```

```text
FRDS2  sampled 4 to 998
growth sampled 0.01 to 0.11, mean 0.05
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
frds2 = result.samples["FRDS2"]
growth = result.samples["biomassOUT"]
print(f"FRDS2  sampled {frds2.min():.0f} to {frds2.max():.0f}")
print(f"growth sampled {growth.min():.2f} to {growth.max():.2f}, "
      f"mean {growth.mean():.2f}")
```

```text
FRDS2  sampled 1 to 998
growth sampled 0.01 to 0.09, mean 0.05
```
:::
::::

The two implementations are separate and use separate random number generators, so their numbers do not match draw by draw. They describe the same distribution, and the agreement of the distributions is the check.

`FRDS2` is sampled across nearly its whole range of 1000 units, so the loop forms most of the space and most draws fall in it. Growth shows the opposite. Its range runs from 0 to 0.1222, and the samples fall between about 0.01 and 0.1 with a mean of about 0.05. Near-uniform sampling almost never reaches a vertex, and the optimum is a corner without volume around it.

A sampled mean describes the shape of the feasible space and does not predict anything. The mean sampled growth of this model is less than half of its optimum, and biology does not cause the difference.

## Choosing a method

The default method of both toolboxes is `crhmc`, which is shown in [Sampling with CRHMC](#sampling-with-crhmc). Without the compiled solver, both toolboxes give a warning and sample with `achr`. The examples in the other sections name `achr` or `chrr`, which need no compiled solver.

The choice depends on the size of the model. The three methods were measured in MATLAB with 1 core per run, and [Comparing sampling methods](sampling-methods.md) has the numbers. A split R-hat below 1.01 means that independent runs agree.

| Model | Result | Method |
|---|---|---|
| Small (53 reactions) | All three methods had a split R-hat below 1.01 and gave the same distribution | Any |
| Genome-scale and context-specific (4105 and 7261 reactions) | `crhmc` alone had a split R-hat below 1.01 | `crhmc` |
| Enzyme-constrained (8010 reactions) | No method had a split R-hat below 1.01. It was 1.017 for `crhmc` and 10.2 for `achr`, and `chrr` did not finish its rounding | `crhmc`, with a longer run |

On yeast-GEM, four `achr` chains of 300 samples did not agree for 50.7 % of the scored reactions (R-hat above 1.1, [Flux sampling convergence and settings](../parameter-tuning/studies/sampling-convergence-calibration.md)). Several runs with different seeds show whether a sample is reliable. In Python, `achr` also differs more between seeds than `chrr` on the example model. The mean ethanol flux of 1000 samples had a standard deviation of 0.04 over eight seeds with `achr` and of 0.01 with `chrr`.

`achr`, `chrr` and `crhmc` draw the near-uniform interior distribution. `randomObjective` (Python `random_objective`) maximises a small random objective each time, so it returns vertices, while the samples of the other methods are interior points. FBA also gives vertices. The random objective replaces the objective of the model, so the vertices are optima of other objectives. Alternative optima of the model objective are sampled when the flux of that objective is first fixed at its optimum.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[chrrSolutions, ~, info] = randomSampling(model, 200, 'method', 'chrr', 'seed', 1);
fprintf('chrr: %d dimensions, MVE converged: %d, %d fixed\n', ...
    info.nDimensions, info.mveConverged, numel(info.fixedRxns));
```

```text
[Warning: The maximum-volume ellipsoid rounding did not converge; the samples may be poorly mixed. Inspect the mveConverged field of the second output.]
chrr: 9 dimensions, MVE converged: 0, 1 fixed
```

:::
:::{tab-item} 🐍 Python
:sync: python

```python
chrr = random_sampling(model, 200, method="chrr", seed=1)
print(f"chrr: {chrr.n_dimensions} dimensions, "
      f"MVE converged: {chrr.mve_converged}, "
      f"{len(chrr.fixed_reactions)} fixed")
```

```text
chrr: 9 dimensions, MVE converged: False, 1 fixed
```
:::
::::

The dimension is a property of the polytope. It is the number of degrees of freedom of the network after the implicitly determined reactions are eliminated. A model with 53 reactions has far fewer than 53, and the two toolboxes, which implement CHRR separately, both compute 9.

`MVE converged: 0` (Python `MVE converged: False`) is a warning that the rounding stopped before it reached its tolerance. MVE is the maximum-volume ellipsoid that is used for the rounding. On this small model, eight runs of 20000 samples gave the same warning and still agreed, with a split R-hat of 1.0001. On yeast-GEM the same warning came with a split R-hat of 3.57, and those samples were not usable ([Comparing sampling methods](sampling-methods.md)). After this warning, compare runs with different seeds or use `crhmc`.

## Sampling with CRHMC

The method `crhmc` draws from the flux polytope with constrained Riemannian Hamiltonian Monte Carlo (CRHMC, [Kook et al. 2022](https://arxiv.org/abs/2202.01908)). The chain starts from an interior point of the polytope, so the method has no warmup points, and it needs neither rounding nor a nullspace basis. It is meant for large and enzyme-constrained models.

On this model of 53 reactions the examples show the call only.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
[crhmcSolutions, ~, info] = randomSampling(model, 200, 'method', 'crhmc', 'seed', 1);
fprintf('%d reactions x %d samples\n', size(crhmcSolutions, 1), size(crhmcSolutions, 2));
fprintf('crhmc: %d dimensions, %d fixed, rhatMax %.4f, stopped by: %s\n', ...
    info.dimension, numel(info.fixedRxns), info.rhatMax, strjoin(unique(info.terminateReason), ', '));
fprintf('FRDS2  sampled %.0f to %.0f\n', ...
    min(crhmcSolutions(idx(1), :)), max(crhmcSolutions(idx(1), :)));
fprintf('growth sampled %.2f to %.2f, mean %.2f\n', ...
    min(crhmcSolutions(idx(2), :)), max(crhmcSolutions(idx(2), :)), mean(crhmcSolutions(idx(2), :)));
```

```text
53 reactions x 200 samples
crhmc: 9 dimensions, 0 fixed, rhatMax 1.0147, stopped by: samples
FRDS2  sampled 1 to 998
growth sampled 0.01 to 0.10, mean 0.05
```

`idx` is the index of `FRDS2` and `biomassOUT` from [Distribution and range](#distribution-and-range). `randomSampling` returns `info` as its third output, after `goodRxns`. `sampleCRHMC(model, 200, 1)` is the same call and returns `info` as its second output.
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
crhmc = random_sampling(model, 200, method="crhmc", seed=1)
info = crhmc.info
print(f"{crhmc.samples.shape[0]} samples x {crhmc.samples.shape[1]} reactions")
print(f"crhmc: {info.dimension} dimensions, {len(info.fixed_rxns)} fixed, "
      f"rhat_max {info.rhat_max:.4f}, "
      f"stopped by: {', '.join(sorted(set(info.terminate_reason)))}")
frds2 = crhmc.samples["FRDS2"]
growth = crhmc.samples["biomassOUT"]
print(f"FRDS2  sampled {frds2.min():.0f} to {frds2.max():.0f}")
print(f"growth sampled {growth.min():.2f} to {growth.max():.2f}, "
      f"mean {growth.mean():.2f}")
```

```text
200 samples x 53 reactions
crhmc: 9 dimensions, 0 fixed, rhat_max 1.0143, stopped by: samples
FRDS2  sampled 2 to 996
growth sampled 0.01 to 0.10, mean 0.05
```

`sample_crhmc(model, 200, seed=1)` is the same call. It returns the samples as an array of reactions by samples, and `info`.
:::
::::

The documentation build does not run these blocks, because the samples depend on the compiled solver files and the processor. The MATLAB output comes from a run with GLPK, RAVEN commit `23ce866` and the Linux x86_64 solver files, on 2026-12-19. The Python output comes from a run with GLPK, the development version of raven-toolbox and the Linux x86_64 solver files, on 2026-12-22. The distribution agrees with the one of `achr` in [Distribution and range](#distribution-and-range).

The dimension of 9 equals the one that `chrr` computes. `info.fixedRxns` (Python `info.fixed_rxns`) lists the reactions that were fixed before sampling because their flux range is below `minFluxWidth` (Python `min_flux_width=`, default 1e-6), and no reaction is listed here. The one fixed reaction of `chrr` is `ethIN`, whose bounds are both 0. `crhmc` does not list reactions with equal bounds. The sampler stops when the effective sample size (ESS) of all chains together reaches the requested number, so that the returned samples are close to independent. This does not bring `info.rhatMax` (Python `info.rhat_max`), the largest split R-hat over the reactions, below 1.01, which is the level at which the chains agree. In MATLAB, the four chains have 19 to 39 effective draws each with the 200 samples above. The value of `info.rhatMax` is 1.0147, and it is 1.0056 with 1000 samples. In Python, the chains have 16 to 30 effective draws each. The value of `info.rhat_max` is 1.0143, and it is 1.0031 with 1000 samples.

What differs from `achr` and `chrr`:

- Warmup. The flux ranges of all reactions come from a flux variability analysis (two LPs per reaction), unless `minFluxWidth` (Python `min_flux_width=`) is 0 or `fluxBounds` (Python `flux_bounds=`) is given. They decide which reactions are fixed.
- Solver files. The compiled solver is not included in RAVEN and raven-toolbox. The files for the platform are downloaded on the first call, in MATLAB by `downloadPolytopeSolver`.
- Run length. `thinning` and `nBurnin` (Python `thinning` and `warmup`) are ignored with a warning, and the run ends when the ESS is reached. `maxTime` (Python `max_time`) ends it earlier, by default after 3600 s, and returns the draws so far with a warning. The field `info.terminateReason` (Python `info.terminate_reason`) gives the reason.
- Seed. `seed` is returned in `info.seed`, and the same seed gives the same samples with the same solver files on the same processor.

A reaction with a range below `minFluxWidth` (Python `min_flux_width=`) is fixed only when no wider reaction gets a smaller range from it. One that is coupled to a wider reaction stays free and is listed in `info.thinFreeRxns` (Python `info.thin_free_rxns`). When the problem with these reactions free is numerically unsamplable, `sampleCRHMC` (Python `sample_crhmc`) repeats the run with them fixed and gives a warning (`RAVEN:sampling` in MATLAB, `SamplingWarning` in Python). The reactions coupled to the fixed ones can then lose range, so the draws are skewed. `info.fallback` is then true, and `info.fallbackReason` (Python `info.fallback_reason`) gives the reason. With `'fallback', false` (Python `fallback=False`) the function stops with an error instead. The options and the fields of `info` are in the API reference of `sampleCRHMC` (Python `sample_crhmc`).

## Sampling a constrained state

Sampling an unconstrained model answers what the network could do, which is rarely the question. The model should be constrained first, by holding growth near its optimum or by fixing a measured flux, and the remaining space is sampled.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
sol = solveLP(model);
floored = setParam(model, 'lb', 'biomassOUT', 0.9 * sol.f);
constrained = randomSampling(floored, 200, 'method', 'achr', 'seed', 1);
ethIdx = getIndexes(model, 'ethOUT', 'rxns');
fprintf('ethanol: free %.2f, growth >= 90%% %.2f\n', ...
    mean(solutions(ethIdx, :)), mean(constrained(ethIdx, :)));
```

```text
ethanol: free 0.77, growth >= 90% 0.04
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
floored = model.copy()
floored.reactions.get_by_id("biomassOUT").lower_bound = 0.9 * model.slim_optimize()
constrained = random_sampling(floored, 200, method="achr", seed=1)
print(f"ethanol: free {result.samples['ethOUT'].mean():.2f}, "
      f"growth >= 90% {constrained.samples['ethOUT'].mean():.2f}")
```

```text
ethanol: free 0.73, growth >= 90% 0.03
```
:::
::::

## Reactions to sample over

The method `randomObjective` (Python `random_objective`) needs reactions that carry flux outside loops, as objectives. Reactions that carry flux through a loop alone are unsuitable, and the two toolboxes screen them out differently. raven-toolbox runs a loopless FVA, the test that [Flux variability](fva.md) applied by hand. RAVEN runs a plain FVA (`getAllowedBounds`) and drops the reactions that reach 0.999 times the largest upper bound or the smallest lower bound of the model (1000 and -1000 in this model), which is where loop flux ends up. Both keep the same 50 reactions here.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[~, goodRxns] = randomSampling(model, 20, 'method', 'randomObjective', 'seed', 1);
fprintf('%d of %d reactions usable as objectives\n', numel(goodRxns), numel(model.rxns));
```

```text
50 of 53 reactions usable as objectives
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.analysis import find_good_reactions

good = find_good_reactions(model)
print(f"{len(good)} of {len(model.reactions)} reactions usable as objectives")
```

```text
50 of 53 reactions usable as objectives
```
:::
::::

The result passed back as `goodRxns` (Python `good_reactions`) on a later call skips the FVA, which is the expensive part of the run on a genome-scale model.

:::{admonition} Troubleshooting
:class: warning

- No seed is set. The numbers change in every run. Set a seed and report it together with the solver, because the warmup points come from LPs and another solver gives another chain, as does a solve of the same model before the sampling with GLPK ([First sample](#first-sample)). The distribution is reported.
- Thinning is too small. Consecutive MCMC steps are correlated, so every 100th step is recorded. This suffices for this model and falls short for a genome-scale model. On yeast-GEM, samples 100 steps apart have a mean correlation of 0.65 to 0.94, depending on the seed, and independent chains disagree on most reactions ([Flux sampling convergence and settings](../parameter-tuning/studies/sampling-convergence-calibration.md)). Reported results need chains with different seeds that agree.
- A mean is read as a prediction. The mean of a sample describes the feasible space and the sampler. It is a feasible state located where most of the volume is, which puts the mean growth below half of the optimum in [Distribution and range](#distribution-and-range). With `randomObjective` (Python `random_objective`) the samples are vertices, and a reaction can average 5 while every sample has it at 0 or 10.
- A model with a wide-open medium is sampled. With an unconstrained medium the space is enormous and the distribution says nothing, so constrain the model first.
- In MATLAB, the sampler raises `RAVEN:sampling`. The flux polytope has an empty interior, the warmup points cannot be generated, or the cone is a single point. Open the medium or check the feasibility of the model first.
- In MATLAB, the `crhmc` method raises `RAVEN:sampling` with a message about the compiled solver. The download of the solver files failed or no files exist for the platform. Set the environment variable `RAVEN_POLYTOPE_SOLVER_DIR` to a folder that holds the solver files, either the bundles under their asset names or the unpacked files in a subfolder named `serial` or `openmp`. A download that failed is not repeated in the same MATLAB session. In Python, the error is `SamplingError`, and the environment variable is `RAVEN_PYTHON_POLYTOPESOLVER`.
- The `crhmc` method warns that thin reactions were fixed, with `RAVEN:sampling` in MATLAB and `SamplingWarning` in Python. The fallback ran, and the draws are skewed for the reactions coupled to the fixed ones. `info.fallbackReason` (Python `info.fallback_reason`) gives the reason, and `'fallback', false` (Python `fallback=False`) returns the error instead.
- `info.terminateReason` (Python `info.terminate_reason`) is `'maxTime'`, or `info.rhatMax` (Python `info.rhat_max`) is above 1.01. The ESS was not reached or the chains disagree. Raise `maxTime` (Python `max_time`) or the number of samples, or combine runs with different seeds.
- Loops are present. The sampled fluxes of the reactions in a loop have no biological meaning. Leave these reactions out of the analysis or close the loop with bounds ([Flux variability](fva.md)).
- The runtime on a genome-scale model is long. `achr` starts with two LPs per reaction for its warmup points, `chrr` starts with an FVA and a rounding step, and `crhmc` starts with an FVA of the flux ranges. The sampling steps after that solve no LP. `randomObjective` (Python `random_objective`) solves one LP per sample. The number of independent draws decides the precision, and `crhmc` stops when their estimated number reaches `nSamples` (Python `n_samples`). Consecutive samples of `achr` and `chrr` are correlated, so the number of recorded samples is higher than the number of independent draws.
:::

## See also

- [Flux variability](fva.md): the ranges that sampling fills in.
- [Comparing sampling methods](sampling-methods.md): the methods side by side.
- [Simulating growth with FBA](fba.md): the single point that sampling surrounds.
- [Deletions and essentiality](deletions.md): the other way to ask what the model depends on.
