# Comparing sampling methods

Effective sample size (ESS) per core-second, split R-hat and agreement with reference chains were measured for the three Markov chain methods of `randomSampling`: artificially centered hit-and-run (ACHR, `achr`), coordinate hit-and-run with rounding (CHRR, `chrr`) and constrained Riemannian Hamiltonian Monte Carlo (CRHMC, `crhmc`). Four models of 53 to 8010 reactions were sampled with 1 core per run. `randomObjective`, which returns vertices, is not part of the comparison ([Random sampling](sampling.md)). raven-toolbox has `achr` and `chrr`, and no released Python equivalent of `crhmc` exists yet, so all measurements reported here come from MATLAB.

## Methods

The methods are called through `randomSampling` with the argument `method`, or through the function in the table. The default method is `crhmc`; if the compiled solver cannot be provided, `randomSampling` and `random_sampling` warn and run `achr`. Setup is the work before the first recorded sample.

| Method | Function | Value of `method` | Setup | Step | Run length |
|---|---|---|---|---|---|
| ACHR | `sampleACHR` | `achr` | two linear programmes (LPs) per reaction for the warmup points | hit-and-run from the running centre of the chain towards a warmup point | `nSamples` times `thinning` steps |
| CHRR | `sampleCHRR` | `chrr` | flux variability analysis (FVA), nullspace, Chebyshev centre, rounding | hit-and-run along one coordinate of the rounded polytope | `nBurnin` steps, then `nSamples` times `thinning` steps |
| CRHMC | `sampleCRHMC` | `crhmc` (default) | FVA, check of thin reactions, interior-point presolve | Hamiltonian step with the metric of the logarithmic barrier of the bounds | until the ESS of the chains reaches `nSamples`, or `maxTime` |

### ACHR

`sampleACHR` ([Kaufman and Smith 1998](https://doi.org/10.1287/opre.46.1.84)) starts with warmup points. `sampleWarmupPoints` maximises and minimises every reaction in turn with an LP, stores the flux vector of each optimum and removes duplicate vectors. Each step takes the direction from the running centre of the chain to a randomly chosen warmup point and moves to a uniformly random point on the part of that line inside the polytope. Every `thinning`-th step is recorded (default 100). The steady state `S v = 0` is restored with a sparse Cholesky factor every 20 steps (every `thinning` steps when `thinning` is below 20) and before each recorded sample. The polytope is not rounded, and `sampleACHR` returns the samples of one chain.

### CHRR

`sampleCHRR` ([Haraldsdóttir et al. 2017](https://doi.org/10.1093/bioinformatics/btx052)) runs `getAllowedBounds` (FVA) and adds every reaction with a range below `fixedWidthTol` (default 1e-7) to the equality constraints at the middle of its range. It computes a dense basis of the nullspace of the equality constraints, finds the Chebyshev centre of the polytope with an LP and rounds the polytope with its maximum-volume inscribed ellipsoid (MVE). When the MVE computation stops before its tolerance, `sampleCHRR` warns and returns `mveConverged` as false in `info`. A step moves along one randomly chosen coordinate of the rounded space. The first `nBurnin` steps (default 1000) are discarded, and every `thinning`-th step is recorded (default 100). `sampleCHRR` returns the samples of one chain.

### CRHMC

`sampleCRHMC` starts the chain from an interior point of the polytope. It needs no warmup LPs, no rounding and no nullspace basis, and it works with the sparse stoichiometric matrix. The chain moves in the subspace `S v = 0`, and the Hessian of the logarithmic barrier of the bounds is the Riemannian metric, so the step shrinks near a bound and stretches along the long directions of the polytope. The step size and the regularisation are tuned during sampling. The solver runs four chains in one call, and the sampler stops when the estimated ESS of all chains together reaches `nSamples` (default 1000) or after `maxTime` seconds (default 3600), in which case it returns the draws so far with a warning. `thinning` and `nBurnin` are not arguments of `sampleCRHMC`.

Before the sampler starts, `sampleCRHMC` calculates the flux ranges with FVA (two LPs per reaction) unless `minFluxWidth` is 0 or `fluxBounds` is given. Reactions with a range below `minFluxWidth` (default 1e-6) are fixed, with the exception described under [Thin reactions](#thin-reactions). The default `solverThreshold` is 1e-1. The compiled solver files are fetched by `downloadPolytopeSolver` on the first call.

## Benchmark design

### Models

| Model | Source | Reactions | Reactions with an FVA range above 1e-6 |
|---|---|---|---|
| smallYeast | `smallYeast.yml` with the setup of [Random sampling](sampling.md): upper bound 1 for `glcIN`, 1000 for `o2IN`, objective `biomassOUT` | 53 | 52 |
| yeast-GEM | `develop` branch of yeast-GEM | 4105 | 2802 |
| ecYeastGEM | version 9.1.1 | 8010 | 6528 |
| GBM_1p1 | context-specific model of Human-GEM 2.2.0 made with `ftINIT` from the RNA-seq data of [Hart et al. 2015](../references.md#data-of-the-sampling-benchmark) | 7261 | 6798 |

In every model, bounds below -1000 or above 1000 and infinite bounds were set to -1000 or 1000. A reaction with an FVA range above 1e-6 is a varying reaction. The FVA ranges of yeast-GEM, ecYeastGEM and GBM_1p1 come from an earlier CRHMC evaluation, and those of smallYeast from `getAllowedBounds`. All ESS and agreement statistics use the varying reactions of the model.

### Runs

Every run used 1 core: MATLAB R2024b with `-singleCompThread` and `maxNumCompThreads(1)`, Gurobi 13.0.1 with `Threads` 1 and `runParallel` false for every FVA. Setup is part of every run, and the time cap applies to the total time.

| Model | Seeds of ACHR and CRHMC | Seeds of CHRR | Time cap (s) | Recorded samples, limit of ACHR and CHRR | Thinning of ACHR | Thinning of CHRR |
|---|---|---|---|---|---|---|
| smallYeast | 8 | 8 | 1200 | 20000 | 100 | 100 |
| yeast-GEM | 4 | 4 | 7200 | 25000 | 2000 | 1108 |
| ecYeastGEM | 4 | 2 | 14400 | 25000 | 2000 | the number of dimensions |
| GBM_1p1 | 4 | 2 | 14400 | 25000 | 2000 | 2126 |

The runs of smallYeast, ecYeastGEM and GBM_1p1 come from a first benchmark, and the runs of yeast-GEM come from a second one that repeated the 12 yeast-GEM runs on nodes without other load. Each run of the second benchmark logged the wall time of its first Gurobi call, which is the wait for the licence plus the start of the library: 0.02 to 0.05 s in 12 of 12 runs (0.014 to 0.038 s for the second call). A wait inside a run is not logged separately, and the wall time minus the CPU time of the MATLAB process is the only measure of it. The first benchmark ran while other jobs used the same Gurobi token server, and its wall times include waits for licence checkouts that were not logged.

| Models | Benchmark | RAVEN commit | Solver files |
|---|---|---|---|
| smallYeast, ecYeastGEM, GBM_1p1 | first, 2026-12-19 | not recorded; the branch with `sampleCRHMC` received commits while the jobs ran | an earlier CI build of the compiled solver, identifier not recorded |
| yeast-GEM | second, 2026-12-20 | `07ae682` | bundle `polytopesampler-v1`, Linux x86_64 |

The thinning of ACHR and CHRR on the large models was chosen in pilot runs. The thinning of CHRR on the large models is the number of dimensions of the sampled polytope (`thinning` 0 in the copy of `sampleCHRR`); the value for ecYeastGEM was not recorded because no CHRR run on that model finished its setup. ACHR and CHRR ran as copies of `sampleACHR` and `sampleCHRR` with a time cap, timers and a limit on the recorded samples. On smallYeast with seed 7, the copies and the functions returned the same 30 samples (largest absolute difference 0). The cap of CHRR is checked after the setup, so the setup of CHRR is limited only by the time limit of the job (17400 s).

CRHMC was called after an own FVA with the objective set to zero:

<!-- run-examples: skip -->

```matlab
t0 = tic;
lpm = model; lpm.c = zeros(numel(model.rxns), 1);
[mn, mx] = getAllowedBounds(lpm, 'runParallel', false);
[samples, info] = sampleCRHMC(model, 1000, seed, 'maxTime', max(60, cap - toc(t0)), ...
    'solverBuild', 'openmp', 'threads', 1, 'fluxBounds', [mn(:) mx(:)], 'runParallel', false);
```

The FVA of the second benchmark was called with `'verifyEnds', true` and the maximum of each range was clamped to its minimum, which skips the LP of an end that an earlier solution already has at the model bound.

The time of this FVA is part of the setup. `sampleCRHMC` returned 1000 samples (`nSamples`) and stopped on its own ESS estimate or on `maxTime`, which is the time cap minus the time already used.

### Measures

- **Total time:** wall-clock seconds from the start of the method, after the model was read, to the end of the run. It is the number of core-seconds of the run.
- **Setup:** the seconds before the first recorded sample. For ACHR it is the computation of the warmup points. For CHRR it is the FVA, the nullspace, the Chebyshev centre and the MVE rounding. For CRHMC it is the total time minus the time of the sampler, which includes the FVA, the check of thin reactions and the presolve.
- **ESS:** the ESS of each varying reaction from the recorded samples, with the autocorrelation computed by fast Fourier transform and the sum of the autocorrelations cut by Geyer's initial positive sequence (pairs of lags). The ESS of CRHMC is the sum over the four chains of the solver, and the ESS of ACHR and CHRR is the ESS of one chain.
- **Minimum ESS per run:** the smallest ESS over the varying reactions of one run, as the median over the runs of a method.
- **ESS per core-second:** the ESS of one coordinate divided by the total time of the run. The minimum coordinate is the varying reaction with the smallest ESS of the run, the median coordinate has the median ESS and the 5 % coordinate has the 5th percentile of the ESS. The tables give the median over the runs of each of these three values.
- **ESS per CPU-second:** the same ESS divided by the CPU time of the MATLAB process (`cputime`), which excludes time that the process waited.
- **Split R-hat:** for every varying reaction, the runs of one method are cut into halves, and the R-hat of Gelman and Rubin is computed over all halves (8 halves for 4 runs, 16 for 8 runs). The tables give the largest value over the reactions. A value below 1.01 means that the runs agree.
- **Agreement:** for each varying reaction, the absolute difference of the means of two samples divided by the pooled standard deviation of the two samples. The tables give the median over the reactions and the share of reactions with a difference above 0.3 standard deviations. The reference for yeast-GEM, ecYeastGEM and GBM_1p1 is the pooled draws of the CRHMC chains of an earlier evaluation, with 16, 22 and 24 chains. smallYeast has no earlier reference, so ACHR and CHRR are compared with the pooled CRHMC runs of this benchmark, and CRHMC with itself: the first against the second half of its seeds.
- **Noise floor:** the median difference that the finite ESS of the two samples produces without any difference of the distributions, 0.6745 times the median over the reactions of the square root of the sum of the reciprocals of the two ESS values. An agreement at or below the noise floor is not distinguishable from sampling noise.
- **Capped runs:** runs that stopped on the time cap before the requested samples were recorded. For CRHMC these are the runs whose `terminateReason` is not `samples`.

The estimator returns an ESS of 2.7 to 3.0 for a coordinate whose autocorrelation stays positive over the whole chain. On synthetic chains of 25000 samples (n = 200 chains each) the same estimator gave a minimum of 2.72 for a random walk (median 4.52) and 2.68 for an AR(1) chain with a coefficient of 0.99999 (median 5.03), and 2.873 for a linear ramp with noise (n = 3). The ESS of such a coordinate is not resolved by the estimator. The median over the runs of the minimum ESS of ACHR and CHRR on yeast-GEM, ecYeastGEM and GBM_1p1 is 2.7 to 3.0 (3.0 for ACHR on yeast-GEM, 2.7 in the other cases), and the ESS per core-second of their minimum coordinate is not resolved either.

## Results

The tables give the median over the runs of a method unless a column states otherwise, and n is the number of runs. The ESS per core-second columns use the total time of the run, including the setup.

### smallYeast

Time and ESS on smallYeast, median over n = 8 runs per method, time cap 1200 s. The minimum ESS per run is the smallest ESS over the 52 varying reactions of a run.

| Method | Runs with samples | Total time (s) | Setup (s) | Minimum ESS per run | ESS per core-second, minimum coordinate | ESS per core-second, median coordinate | ESS per core-second, 5 % coordinate |
|---|---|---|---|---|---|---|---|
| ACHR | 8 of 8 | 17 | 2 | 7078 | 395 | 999 | 767 |
| CHRR | 8 of 8 | 13 | 9 | 13981 | 1030 | 1276 | 1083 |
| CRHMC | 8 of 8 | 19 | 11 | 821.0 | 43.4 | 49.9 | 46.4 |

Agreement and diagnostics on smallYeast, n = 8 runs per method. ACHR and CHRR are compared with the pooled CRHMC runs and CRHMC with the second half of its own seeds, over 52 reactions.

| Method | Split R-hat, maximum | Agreement, median | Noise floor | Reactions above 0.3 sd | Runs with a warning | Capped runs |
|---|---|---|---|---|---|---|
| ACHR | 1.0001 | 0.005 | 0.008 | 0.0 % | 0 of 8 | 0 of 8 |
| CHRR | 1.0001 | 0.003 | 0.008 | 0.0 % | 8 of 8 | 0 of 8 |
| CRHMC | 1.0003 | 0.020 | 0.015 | 0.0 % | 0 of 8 | 0 of 8 |

ACHR and CHRR recorded 20000 samples per run and no run reached the cap. CRHMC returned 1000 samples per run and stopped on its own ESS estimate (`terminateReason` `samples`) in 8 of 8 runs. The minimum ESS per run by the benchmark estimator was 821.0 for CRHMC, 7078 for ACHR and 13981 for CHRR. The ESS per recorded sample was 0.8210 at the minimum coordinate and 0.9508 at the median coordinate for CRHMC, 0.3539 and 0.8789 for ACHR, and 0.6990 and 0.8625 for CHRR.

The total time was 13 to 19 s for the three methods. The ESS per core-second of the minimum coordinate was 395 for ACHR and 1030 for CHRR, against 43.4 for CRHMC. CHRR warned that the MVE rounding did not converge in 8 of 8 runs (`mveConverged` false in all of them), as in the [example on the Random sampling page](sampling.md#choosing-a-method). Its split R-hat maximum was 1.0001 and its agreement 0.003 standard deviations.

The split R-hat maximum was at most 1.0003 for all three methods. The agreement of ACHR (0.005) and CHRR (0.003) with the pooled CRHMC runs is below the noise floor of 0.008. The 95th percentile of the difference was 0.014 for ACHR and 0.016 for CHRR, and the median ratio of the standard deviations was 0.997 and 0.999. The two halves of the CRHMC seeds differ by a median of 0.020 standard deviations, against a noise floor of 0.015.

### yeast-GEM

Time and ESS on yeast-GEM, median over n = 4 runs per method, time cap 7200 s.

| Method | Runs with samples | Total time (s) | Setup (s) | Minimum ESS per run | ESS per core-second, minimum coordinate | ESS per core-second, median coordinate | ESS per core-second, 5 % coordinate |
|---|---|---|---|---|---|---|---|
| ACHR | 4 of 4 | 6447 | 1005 | 3.0 | 0.00047 | 0.267 | 0.00149 |
| CHRR | 4 of 4 | 3025 | 1542 | 2.7 | 0.00090 | 0.00787 | 0.00131 |
| CRHMC | 4 of 4 | 5331 | 745 | 609.3 | 0.113 | 0.173 | 0.149 |

Agreement and diagnostics on yeast-GEM, n = 4 runs per method, over 2768 (ACHR), 2704 (CHRR) and 2769 (CRHMC) reactions. The reference is the earlier CRHMC evaluation (16 chains).

| Method | Split R-hat, maximum | Agreement, median | Noise floor | Reactions above 0.3 sd | Runs with a warning | Capped runs |
|---|---|---|---|---|---|---|
| ACHR | 2.4550 | 0.024 | 0.011 | 9.4 % | 0 of 4 | 1 of 4 |
| CHRR | 3.5670 | 1.294 | 0.066 | 96.3 % | 4 of 4 | 0 of 4 |
| CRHMC | 1.0033 | 0.013 | 0.014 | 0.0 % | 0 of 4 | 0 of 4 |

The yeast-GEM runs are from the second benchmark (RAVEN commit `07ae682`, bundle `polytopesampler-v1`).

ACHR stopped on the time cap in 1 of 4 runs and recorded 22772 to 25000 samples per run. Its minimum ESS per run was 3.0, and the minimum coordinate gave 0.00047 per core-second against 0.113 for CRHMC. The median coordinate gave 0.267 per core-second for ACHR and 0.173 for CRHMC, and the 5 % coordinate 0.00149 and 0.149. The split R-hat maximum of ACHR was 2.4550, with 10.9 % of the varying reactions above 1.1 and 23.5 % above 1.01. The agreement with the reference had a median of 0.024 (noise floor 0.011), a 95th percentile of 0.469 and a maximum of 2.24.

CHRR spent 1542 s of its 3025 s on setup (median), of which the FVA took 505.8 s and the MVE rounding 961.8 s. The MVE rounding did not converge in 4 of 4 runs and every run warned. The minimum ESS per run was 2.7. The split R-hat maximum was 3.5670, with 38.7 % of the reactions above 1.1. The samples do not agree with the reference: the median difference was 1.294 standard deviations against a noise floor of 0.066, 96.3 % of the reactions differed by more than 0.3 standard deviations, and the median ratio of the standard deviations was 0.153.

CRHMC stopped on its own ESS estimate in 4 of 4 runs and recorded 1000 samples in each. The minimum ESS per run by the benchmark estimator was 609.3, and the ESS per core-second of the minimum coordinate was 0.113 as the median of the run values 0.11334, 0.09761, 0.11214 and 0.12024. The split R-hat maximum was 1.0033, and the agreement with the reference was 0.013 standard deviations at a noise floor of 0.014, with no reaction above 0.3 standard deviations. The FVA took 683.4 s of the 745 s of setup.

### ecYeastGEM

Time and ESS on ecYeastGEM, median over n = 4 runs of ACHR and CRHMC and n = 2 runs of CHRR, time cap 14400 s.

| Method | Runs with samples | Total time (s) | Setup (s) | Minimum ESS per run | ESS per core-second, minimum coordinate | ESS per core-second, median coordinate | ESS per core-second, 5 % coordinate |
|---|---|---|---|---|---|---|---|
| ACHR | 4 of 4 | 13932 | 3696 | 2.7 | 0.00020 | 0.0177 | 0.00027 |
| CHRR | 0 of 2 | no samples | no samples | no samples | no samples | no samples | no samples |
| CRHMC | 4 of 4 | 14693 | 2751 | 140.6 | 0.00954 | 0.0178 | 0.0146 |

Agreement and diagnostics on ecYeastGEM, n = 4 runs per method, over 6363 (ACHR) and 6369 (CRHMC) reactions. The reference is the earlier CRHMC evaluation (22 chains).

| Method | Split R-hat, maximum | Agreement, median | Noise floor | Reactions above 0.3 sd | Runs with a warning | Capped runs |
|---|---|---|---|---|---|---|
| ACHR | 10.2089 | 0.042 | 0.024 | 27.8 % | 0 of 4 | 2 of 4 |
| CHRR | no samples | no samples | no samples | no samples | no samples | no samples |
| CRHMC | 1.0167 | 0.022 | 0.023 | 0.0 % | 4 of 4 | 4 of 4 |

Both CHRR runs ended at the time limit of the job (17400 s) without a sample. Their FVA took 3596 s and 4437 s, and the MVE rounding had not finished at the limit.

ACHR stopped on the time cap in 2 of 4 runs. Its minimum ESS per run was 2.7, the minimum coordinate gave 0.00020 per core-second and the 5 % coordinate 0.00027. The median coordinate gave 0.0177 for ACHR and 0.0178 for CRHMC. The split R-hat maximum of ACHR was 10.2089, with 31.7 % of the reactions above 1.1, and 27.8 % of the reactions differed from the reference by more than 0.3 standard deviations (95th percentile of the difference 2.366).

CRHMC stopped on `maxTime` in 4 of 4 runs and recorded 140 to 339 samples (median 291.5). The minimum ESS per run was 140.6, against the requested 1000, and the minimum, median and 5 % coordinates gave 0.00954, 0.0178 and 0.0146 per core-second. The split R-hat maximum was 1.0167, with 0.3 % of the reactions above 1.01. The agreement with the reference was 0.022 (noise floor 0.023), with no reaction above 0.3 standard deviations.

### GBM_1p1

Time and ESS on GBM_1p1, median over n = 4 runs of ACHR and CRHMC and n = 2 runs of CHRR, time cap 14400 s.

| Method | Runs with samples | Total time (s) | Setup (s) | Minimum ESS per run | ESS per core-second, minimum coordinate | ESS per core-second, median coordinate | ESS per core-second, 5 % coordinate |
|---|---|---|---|---|---|---|---|
| ACHR | 4 of 4 | 12245 | 2052 | 2.7 | 0.00022 | 0.00470 | 0.00037 |
| CHRR | 0 of 2 | no samples | no samples | no samples | no samples | no samples | no samples |
| CRHMC | 4 of 4 | 14405 | 1222 | 304.5 | 0.0211 | 0.0357 | 0.0298 |

Agreement and diagnostics on GBM_1p1, n = 4 runs per method, over 6727 reactions. The reference is the earlier CRHMC evaluation (24 chains).

| Method | Split R-hat, maximum | Agreement, median | Noise floor | Reactions above 0.3 sd | Runs with a warning | Capped runs |
|---|---|---|---|---|---|---|
| ACHR | 3.1780 | 0.086 | 0.043 | 21.3 % | 0 of 4 | 0 of 4 |
| CHRR | no samples | no samples | no samples | no samples | no samples | no samples |
| CRHMC | 1.0047 | 0.015 | 0.015 | 0.0 % | 4 of 4 | 4 of 4 |

The two CHRR runs finished their setup after 16699 s and 15957 s, which is after the cap of 14400 s, and each recorded 1 sample. The setup of the first run was an FVA of 4713.6 s, a nullspace of 99.6 s, a Chebyshev centre of 415.2 s and an MVE rounding of 11468 s. The second run took 3881.6 s, 99.4 s, 404.6 s and 11568 s for the same steps. No statistics were computed for CHRR.

ACHR recorded 25000 samples per run and no run reached the cap. Its minimum ESS per run was 2.7. The minimum, median and 5 % coordinates gave 0.00022, 0.0047 and 0.00037 per core-second, against 0.0211, 0.0357 and 0.0298 for CRHMC. The split R-hat maximum of ACHR was 3.1780, with 28.6 % of the reactions above 1.1. The agreement with the reference was 0.086 (noise floor 0.043), and 21.3 % of the reactions differed by more than 0.3 standard deviations.

CRHMC stopped on `maxTime` in 4 of 4 runs and recorded 501 to 630 samples (median 566.5). The minimum ESS per run was 304.5, and the split R-hat maximum was 1.0047. The agreement with the reference was 0.015 at a noise floor of 0.015.

### ESS per CPU-second

The wall time of a run exceeds the CPU time of the MATLAB process. The difference includes waits inside the run, among them licence checkouts, which were not logged separately, and for yeast-GEM it is the only measure of them (see [Runs](#runs)). The CPU time was not recorded in the runs on smallYeast.

ESS per CPU-second on the large models, median over n = 4 runs per method.

| Model | Method | CPU time of the MATLAB process (s) | Total time (s) | ESS per CPU-second, minimum coordinate | ESS per CPU-second, median coordinate |
|---|---|---|---|---|---|
| yeast-GEM | ACHR | 5627 | 6447 | 0.00052 | 0.298 |
| yeast-GEM | CHRR | 2937 | 3025 | 0.00093 | 0.00855 |
| yeast-GEM | CRHMC | 4647 | 5331 | 0.126 | 0.196 |
| ecYeastGEM | ACHR | 11115 | 13932 | 0.00025 | 0.0219 |
| ecYeastGEM | CRHMC | 13621 | 14693 | 0.0103 | 0.0193 |
| GBM_1p1 | ACHR | 11228 | 12245 | 0.00025 | 0.00515 |
| GBM_1p1 | CRHMC | 14212 | 14405 | 0.0214 | 0.0373 |

### Thin reactions

A thin reaction has an FVA range below `minFluxWidth` (1e-6 for `sampleCRHMC`). The three methods set these reactions differently:

- `sampleCRHMC` fixes a thin reaction to the end of its range nearest to zero only after a second FVA shows that the range of no wider reaction decreases. A thin reaction that is coupled to a wider one stays free and is sampled exactly (`info.thinFreeRxns`). When this makes the problem numerically unsamplable, the fallback repeats the run with these reactions fixed, warns with `RAVEN:sampling`, and the draws of the coupled reactions are skewed (`info.fallback` true).
- `sampleCHRR` fixes every reaction with a range below `fixedWidthTol` (1e-7) at the middle of the range, also when it is coupled to a wider reaction.
- `sampleACHR` does not move a reaction whose bounds, or whose values in all warmup points, differ by less than 1e-9.

On yeast-GEM, 17 reactions have a range between 1e-9 and 1e-6 and are coupled to 170 wider reactions, among them growth, through coefficients of about 1e-6 (header of `sampleCRHMC`). Fixing the 17 reactions fixed the 170 as well, and growth was sampled as 0. The fallback was used in 0 of the 20 CRHMC runs of this benchmark (8 on smallYeast and 4 on each of the other models). The benchmark did not count thin reactions for ACHR and CHRR.

## Barrier Hamiltonian Monte Carlo

Barrier Hamiltonian Monte Carlo (BHMC, [Noble et al. 2023](https://arxiv.org/abs/2210.11925)) adds a reversibility check to the integrator step of CRHMC: each step is integrated backwards, and a step whose backward result differs from its start by more than a tolerance is rejected. RAVEN has no function for BHMC. The phase 1 comparison ran the code of the authors (PolytopeSamplerMatlab with the BHMC step, their precompiled solver files, instrumented to return the draws and the ESS) next to `sampleCRHMC` on yeast-GEM, with 4 seeds per method, 1 core per run, a target of 1000 ESS by the internal estimator of the sampler (the same module in all arms) and a limit of 7200 s. It did not include ecYeastGEM or GBM_1p1.

Phase 1 on yeast-GEM, n = 4 runs per method, 4 chains per run. Values are the range over the 4 runs. The ESS is the sum over the chains of the same estimator as in the benchmark, with the minimum over the coordinates with a standard deviation above 1e-6, and the ESS per core-second divides the minimum ESS by the wall time of the run, which includes the setup (the FVA of 474 to 978 s and the presolve for `sampleCRHMC`, the presolve for the other methods).

| Method | Runs that stopped at the time limit | Draws per run | Minimum ESS per run | ESS per core-second, minimum coordinate | Split R-hat, maximum |
|---|---|---|---|---|---|
| `sampleCRHMC` | 0 of 4 | 1000 | 536 to 622 | 0.1052 to 0.1243 | 1.010 to 1.013 |
| CRHMC of the authors (`sample`) | 2 of 4 | 1020 to 1155 | 785 to 830 | 0.1094 to 0.1196 | 1.007 to 1.014 |
| BHMC (`sample_GL_v2`) | 4 of 4 | 25 to 131 | 14 to 70 | 0.0019 to 0.0097 | 1.098 to 2.486 |
| BHMC (`sample_GL`) | 4 of 4 | 16 to 327 | 10 to 169 | 0.0013 to 0.0234 | 2.455 to 178.108 |

In a second set of runs with the presolve tolerance `ipmDistanceTol` of the authors' code set to 1e-12 (n = 4 per method), upstream CRHMC stopped at the time limit in 4 of 4 runs with 303 to 350 draws, a minimum ESS of 219 to 252 and a split R-hat maximum of 1.0177 to 1.0274. BHMC (`sample_GL_v2`) returned 12 draws and a minimum ESS of 12 in each of the 4 runs. For this set only the number of draws, the minimum ESS, the split R-hat maximum and the time were recorded.

With the default presolve tolerance of 1e-8 (the rows of upstream CRHMC and BHMC above), the presolve of the authors' code fixed 1473 coordinates, including reactions that carry flux, and growth was 0 in every draw. The polytope that these runs sampled differs from the one of `sampleCRHMC`, where growth had a mean of 0.0070 to 0.0071 with a standard deviation of 0.0008. The agreement with the 16 earlier reference chains (2579 reactions with an FVA range of at least 0.1) was a median of 0.012 standard deviations for `sampleCRHMC` and 0.093 for upstream CRHMC at 1e-8, against a noise floor of 0.015 between two halves of the reference.

A synthetic test sampled truncated Gaussian densities on a cube and on a simplex of dimension 5 and 10, with 10 runs per method, and compared the first moment with the value from long runs of a Metropolis sampler (MALA on the cube, independence sampler on the simplex). The difference was 0.0 to 0.2 % for the vendored sampler of `sampleCRHMC` and -1.3 to +1.4 % for the two BHMC variants (`sample_GL_v2` and `sample_GL`).

Limits of this comparison: 1 core, yeast-GEM only, 4 seeds per method, a code state of the authors from about 23 December 2021 with their precompiled solver files, and a presolve tolerance that differs between `sampleCRHMC` and the arms of the first set.

## Suitability by model type

Each entry states a condition and the measurement behind it. Values are medians over runs on 1 core and include the setup, and the agreement of CRHMC is measured against its own earlier chains.

- **Small models.** On smallYeast (53 reactions) the three methods had a split R-hat maximum of 1.0001 to 1.0003 and agreed within 0.02 standard deviations (noise floors 0.008 and 0.015). The ESS per core-second of the minimum coordinate was 395 for ACHR, 1030 for CHRR and 43.4 for CRHMC, and the total time was 13 to 19 s. CHRR warned about the MVE rounding in 8 of 8 runs.
- **Medium and genome-scale models.** On yeast-GEM (4105 reactions) the minimum coordinate gave 0.00047 (ACHR), 0.00090 (CHRR) and 0.113 (CRHMC) per core-second. The median coordinate gave 0.267 for ACHR, 0.00787 for CHRR and 0.173 for CRHMC. Only CRHMC had a split R-hat maximum below 1.01 (1.0033, against 2.4550 and 3.5670) and agreed with the reference within the noise floor. On GBM_1p1 (7261 reactions) the three coordinates gave 0.0211, 0.0357 and 0.0298 per core-second for CRHMC and 0.00022, 0.0047 and 0.00037 for ACHR, and CHRR finished no sampling within 14400 s.
- **Enzyme-constrained models.** On ecYeastGEM (8010 reactions) none of the runs reached 1000 ESS at the minimum coordinate within 14400 s: the median of the minimum ESS per run was 140.6 for CRHMC and at the estimator limit of 2.7 for ACHR. The median coordinate gave 0.0177 (ACHR) and 0.0178 (CRHMC) per core-second, and the 5 % coordinate 0.00027 and 0.0146. The split R-hat maximum was 1.0167 for CRHMC and 10.2089 for ACHR. CHRR did not finish its rounding within 17400 s.
- **Models with very thin or tightly coupled reactions.** `sampleCRHMC` keeps a thin reaction free when it is coupled to a wider one, and it used the fallback in 0 of 20 runs. On yeast-GEM, fixing the 17 thin reactions fixed growth at 0, and the arms of the BHMC comparison with the presolve tolerance of 1e-8 had growth at 0 in every draw. The benchmark did not measure the effect of the thin reaction rules of ACHR and CHRR.
- **Samples that must agree between independent runs.** A split R-hat maximum below 1.01 over the varying reactions was reached by CRHMC on yeast-GEM (1.0033) and GBM_1p1 (1.0047), by all three methods on smallYeast, and by no method on ecYeastGEM (CRHMC 1.0167, share of reactions above 1.01 of 0.003).
- **Uniform samples.** ACHR and CHRR agreed with the pooled CRHMC runs on smallYeast to 0.005 and 0.003 standard deviations (noise floor 0.008). On yeast-GEM, the CHRR samples differed from the CRHMC reference by 1.294 standard deviations, and 96.3 % of the reactions differed by more than 0.3 standard deviations. A sample of vertices is returned by `randomObjective` and was not part of this benchmark.
- **Rough distributions.** On yeast-GEM the median coordinate of ACHR had an ESS per core-second of 0.267 against 0.173 for CRHMC, with a median ESS per run of 1677.2 for ACHR and 917.5 for CRHMC. The 5 % coordinate had 9.5 for ACHR and 788.9 for CRHMC. On GBM_1p1 the median coordinate gave 0.0047 for ACHR and 0.0357 for CRHMC.

## Limits of the benchmark

- 1 core per run. The behaviour of the methods with several cores or several workers was not measured.
- The defaults of `sampleCRHMC` for `solverThreshold` (1e-1) and `minFluxWidth` (1e-6) were used, and the defaults of `fixedWidthTol` for CHRR. Other values were not measured.
- No run used `randomObjective`.
- Models with integrated proteomics data were not sampled.
- No Python sampler was measured.
- One MATLAB version (R2024b) and one Gurobi version (13.0.1) were used. The RAVEN commit of the jobs on smallYeast, ecYeastGEM and GBM_1p1 was not recorded, and the branch with `sampleCRHMC` received commits while they ran. The yeast-GEM jobs ran at commit `07ae682`, and their FVA used `'verifyEnds', true`. The CRHMC runs on ecYeastGEM and GBM_1p1 may have run the FVA without it, so their setup times are not comparable with those of yeast-GEM.
- CHRR on ecYeastGEM and GBM_1p1 has no samples, and the ACHR and CHRR minimum ESS on the three large models is at the limit of the estimator.
- The reference chains of yeast-GEM, ecYeastGEM and GBM_1p1 were drawn by CRHMC. The agreement of CRHMC with them measures the repeatability of CRHMC, and the agreement of ACHR and CHRR with them measures their difference from CRHMC.
- The wall times of smallYeast, ecYeastGEM and GBM_1p1 include waits for Gurobi licence checkouts from a shared token server. The wall times of yeast-GEM include only waits inside a run, which were not logged separately.

## See also

- [Random sampling](sampling.md): the call of each method, the options and the diagnostics.
- [Flux variability](fva.md): the ranges that CHRR and CRHMC compute before sampling.
- [Flux sampling convergence and settings](../parameter-tuning/studies/sampling-convergence-calibration.md): the autocorrelation and R-hat of ACHR and CHRR in raven-toolbox.
