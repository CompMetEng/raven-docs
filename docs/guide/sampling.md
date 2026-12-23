# Random sampling

Flux variability gives the extremes that a reaction can reach. Sampling draws many flux vectors from the feasible space and gives the distribution between the extremes, which is how the vectors are spread. A range of 0 to 10 does not show whether the flux is mostly 0, mostly 10 or evenly spread, and a sample does.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `randomSampling` | `random_sampling` | sample the flux space with one of [four methods](#choosing-a-method) |
| `randomSampling` (output `goodRxns`) | `find_good_reactions` | reactions usable as random objectives |
| `getFluxZ` | `get_flux_z` | compare two samples, reaction by reaction |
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

## Choosing a method

The argument `method` of `randomSampling` (Python `random_sampling`) selects the method:

| Method | What it draws | Models |
|---|---|---|
| `crhmc` (default) | points from the whole flux space, with constrained Riemannian Hamiltonian Monte Carlo (CRHMC) | all sizes, including enzyme-constrained models |
| `achr` | points from the whole flux space, with artificially centred hit-and-run | small models |
| `chrr` | points from the whole flux space, with coordinate hit-and-run with rounding | small models, with a `thinning` of 1000 |
| `randomObjective` (Python `random_objective`) | the optimum of a random objective for each sample | all sizes; the samples are corners of the flux space |

On genome-scale models, independent runs of `crhmc` agreed with each other and runs of `achr` and `chrr` did not, also with 10 times their default thinning. The study [Flux sampling convergence and settings](../parameter-tuning/studies/sampling-convergence-calibration.md) has the numbers for five models, from *E. coli* core to Human-GEM and an enzyme-constrained yeast-GEM.

`crhmc` needs a compiled solver, which is downloaded on the first call. If no method is given and the solver is not available, both toolboxes give a warning and sample with `achr`. The examples use `achr` and `chrr` where possible, because the model is small and these methods need no compiled solver.

`achr`, `chrr` and `crhmc` draw from the same near-uniform distribution. `randomObjective` (Python `random_objective`) draws from another one: it optimises a small random objective each time, so its samples are vertices, as FBA solutions are. The random objective replaces the objective of the model. To sample alternative optima of the model objective, first fix the flux of that objective at its optimum.

## First sample

Both toolboxes take a `seed`. A seed is set in every run, because a chain without a seed differs in every run and a result cannot be reproduced.

The same seed gives the same numbers only with the same solver, solver version and platform. The `achr` sampler starts from warmup points that come from two linear programmes (LPs) per reaction, and another solver returns other vertices as warmup points. The chain is then different and the distribution is the same. The examples print few decimals for this reason.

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
FRDS2  sampled 11 to 990
growth sampled 0.01 to 0.09, mean 0.05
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
FRDS2  sampled 18 to 996
growth sampled 0.01 to 0.10, mean 0.05
```
:::
::::

The two implementations are separate and use separate random number generators, so their numbers do not match draw by draw. They describe the same distribution, and the agreement of the distributions is the check.

`FRDS2` is sampled across nearly its whole range of 1000 units, so the loop forms most of the space and most draws fall in it. Growth shows the opposite. Its range runs from 0 to 0.1222, and the samples fall between about 0.01 and 0.1 with a mean of about 0.05. Near-uniform sampling almost never reaches a vertex, and the optimum is a corner without volume around it.

A sampled mean describes the shape of the feasible space and does not predict anything. The mean sampled growth of this model is less than half of its optimum, and biology does not cause the difference.

## Sampling with CRHMC

For a genome-scale model, `crhmc` ([Kook et al. 2022](https://arxiv.org/abs/2202.01908)) is the method to use. The call is the same for a small model:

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

`idx` is the index of `FRDS2` and `biomassOUT` from [Distribution and range](#distribution-and-range). `randomSampling` returns `info` as its third output, after `goodRxns`.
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

:::
::::

The documentation build does not run these blocks, because the samples depend on the compiled solver files and the processor. The outputs come from runs with HiGHS. The distribution agrees with the one of `achr` in [Distribution and range](#distribution-and-range). The dimension is the number of independent fluxes after the determined reactions are removed.

`info` shows whether the run can be used:

- `info.terminateReason` (Python `info.terminate_reason`) is `samples` when the run reached the requested number of effective samples. This is the number of independent samples with the same information, summed over all chains. It is `maxTime` when the run stopped at the time limit. Any other value also means that the number was not reached.
- `info.rhatMax` (Python `info.rhat_max`) is the largest split R-hat of the reactions. R-hat compares the variation between chains with the variation within them, and a value below 1.01 means that the chains agree. The 200 samples of the example are too few for this. With 1000 samples the value is 1.006 in RAVEN and 1.003 in raven-toolbox.

`maxTime` (Python `max_time`) limits the time of the sampler, by default to 8 hours. At the limit, the samples drawn so far are returned with a warning. ecYeastGEM and Human-GEM need several hours per run, and the number of samples in that time depends on the computer and the number of cores ([Time limit](../parameter-tuning/studies/sampling-convergence-calibration.md#time-limit)). If `info.rhatMax` (Python `info.rhat_max`) is above 1.01, raise `nSamples` (Python `n_samples`), and also `maxTime` (Python `max_time`) if the run stopped at the time limit.

`thinning` and `nBurnin` (Python `thinning` and `warmup`) have no effect on `crhmc`, which gives a warning when they are set.

### Reactions with a very narrow flux range

Before sampling, `crhmc` calculates the flux range of every reaction with a flux variability analysis (two LPs per reaction). The step is skipped when `minFluxWidth` (Python `min_flux_width`) is 0, and ranges that are already known can be given with the argument `fluxBounds` (Python `flux_bounds`).

A reaction with a range below `minFluxWidth` (Python `min_flux_width`), by default 1e-6, is fixed and listed in `info.fixedRxns` (Python `info.fixed_rxns`), unless this would reduce the range of a wider reaction. In that case it stays free and is listed in `info.thinFreeRxns` (Python `info.thin_free_rxns`). No reaction is listed for `smallYeast`. The one fixed reaction of `chrr` in [Checking convergence](#checking-convergence) is `ethIN`, whose bounds are both 0, and `crhmc` does not list reactions with equal bounds.

When the model cannot be sampled with these narrow reactions free, the run is repeated with them fixed. A warning is given (`RAVEN:sampling` in MATLAB, `SamplingWarning` in Python), `info.fallback` is true, and `info.fallbackReason` (Python `info.fallback_reason`) has the reason. The samples of the reactions that are coupled to the fixed ones are then skewed. With `'fallback', false` (Python `fallback=False`), the function stops with an error instead.

## Checking convergence

A sample can be used when independent runs agree. `crhmc` reports the agreement of its chains in `info`. `achr` and `chrr` have no such output, so they are run again with another seed and the two samples are compared.

`getFluxZ` (Python `get_flux_z`) gives one Z score per reaction: the difference between the two means, divided by the square root of the sum of the two variances. Two runs of the same model should give values near 0. For 200 independent samples of this model, chance alone gives a largest value of up to about 0.2. A larger value shows that the chains have not converged.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
repeated = randomSampling(model, 200, 'method', 'achr', 'seed', 2);
zSeeds = getFluxZ(solutions, repeated);
fprintf('largest difference between two seeds: %.1f\n', max(abs(zSeeds)));
```

```text
largest difference between two seeds: 0.2
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.analysis import get_flux_z

repeated = random_sampling(model, 200, method="achr", seed=2)
z_seeds = get_flux_z(result.samples, repeated.samples)
print(f"largest difference between two seeds: {z_seeds.abs().max():.1f}")
```

```text
largest difference between two seeds: 0.1
```
:::
::::

On yeast-GEM with the default thinning, the 99th percentile of this difference was 2.5 in RAVEN and 2.0 in raven-toolbox for `achr`, and 0.08 for `crhmc` in both. A plausible growth rate does not show convergence: the median growth rates of `achr` and `crhmc` differed by less than 0.1 % on the same models ([Comparison with a reference](../parameter-tuning/studies/sampling-convergence-calibration.md#comparison-with-a-reference)).

Consecutive samples of `achr` and `chrr` are correlated, so only every 1000th step of `achr` and every 100th step of `chrr` is recorded. `thinning` changes this number. On *E. coli* core, `chrr` needed a `thinning` of 1000 for an R-hat below 1.01 in all reactions. On genome-scale models, 10 times the default was not sufficient for either method.

`chrr` also reports whether its rounding of the flux space converged:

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

The dimension is the same as with `crhmc`.

`MVE converged: 0` (Python `MVE converged: False`) means that the calculation of the maximum-volume ellipsoid (MVE), which is used for the rounding, stopped before it reached its tolerance. On this small model, eight runs of 20000 samples gave the same warning and still agreed, with a split R-hat of 1.0001. On yeast-GEM, runs with this warning did not agree, with a split R-hat of 3.57 ([Earlier measurements](../parameter-tuning/studies/sampling-convergence-calibration.md#earlier-measurements)). After this warning, compare runs with different seeds or use `crhmc`.

## Sampling a constrained state

Without constraints, the samples show what the network could do under any condition. To sample a condition, constrain the model first, for example by holding growth near its optimum or by fixing a measured flux. The remaining space is then sampled.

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
ethanol: free 0.75, growth >= 90% 0.03
```
:::
::::

## Comparing two conditions

`getFluxZ` (Python `get_flux_z`) also compares the samples of two conditions. The first argument is the reference, and a positive value is an increase in the second condition. Both samples need the same reactions.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
z = getFluxZ(solutions, constrained);
fprintf('ethanol %.0f, growth %.0f\n', z(ethIdx), z(idx(2)));
```

```text
ethanol -2, growth 3
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
z = get_flux_z(result.samples, constrained.samples)
print(f"ethanol {z['ethOUT']:.0f}, growth {z['biomassOUT']:.0f}")
```

```text
ethanol -2, growth 3
```
:::
::::

Ethanol production decreases and growth increases when at least 90 % of the maximal growth is required. Both values are far above the difference between two seeds in [Checking convergence](#checking-convergence), so the sampler does not explain them.

The Z score is the change relative to the spread of the two distributions. More samples make it more precise and do not make it larger. A decrease of a flux that is negative in both conditions is an increase of its size, so the sign is read together with the direction of the reaction.

## Reactions for random objectives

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

- Two runs of `achr` or `chrr` with different seeds disagree. The chains have not converged. Use `crhmc`, or raise `thinning` on a small model ([Checking convergence](#checking-convergence)).
- `crhmc` stops at `maxTime` (Python `max_time`). The result has fewer effective samples than requested. Compare `info.rhatMax` (Python `info.rhat_max`) with 1.01, and raise the limit if it is above.
- In MATLAB, the sampler raises `RAVEN:sampling`. The flux polytope has an empty interior, the warmup points cannot be generated, or the cone is a single point. Open the medium or check the feasibility of the model first.
- In MATLAB, the `crhmc` method raises `RAVEN:sampling` with a message about the compiled solver. The download of the solver files failed or no files exist for the platform. Set the environment variable `RAVEN_POLYTOPE_SOLVER_DIR` to a folder that holds the solver files, either the bundles under their asset names or the unpacked files in a subfolder named `serial` or `openmp`. A download that failed is not repeated in the same MATLAB session. In Python, the error is `SamplingError`, and the environment variable is `RAVEN_PYTHON_POLYTOPESOLVER`.
- Loops are present. The sampled fluxes of the reactions in a loop have no biological meaning. Leave these reactions out of the analysis or close the loop with bounds ([Flux variability](fva.md)).
- The run takes long before the first sample. `achr` solves two LPs per reaction for its warmup points, and `chrr` and `crhmc` start with a flux variability analysis. The sampling steps after that solve no LP. `randomObjective` (Python `random_objective`) solves one LP per sample.
:::

## See also

- [Flux variability](fva.md): the ranges that sampling fills in.
- [Flux sampling convergence and settings](../parameter-tuning/studies/sampling-convergence-calibration.md): the agreement of independent runs with up to three methods on five models.
- [Simulating growth with FBA](fba.md): the single point that sampling surrounds.
- [Deletions and essentiality](deletions.md): the other way to ask what the model depends on.
