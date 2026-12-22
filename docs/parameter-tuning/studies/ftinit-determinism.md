# Reproducibility of ftINIT

The mixed-integer linear program (MILP) of ftINIT has many solutions with the same score. Two builds from the same data can therefore differ, and the difference depends on the solver seed. RAVEN and raven-toolbox differ from each other by the same amount.

Two builds of one cell line with different seeds differed by about 108 reactions in MATLAB and 125 in Python, of 4600 to 6300 reactions. Two cell lines differed by about 3010. The default settings are therefore sufficient to compare cell lines. A difference of fewer than about 150 reactions between two models has no meaning.

## Differences between builds

| Setting | Reactions between seeds, MATLAB | Reactions between seeds, Python | Predicted essential genes between seeds, Python |
|---|---|---|---|
| Default | 108 (103 to 132) | 125 (93 to 151) | 9 |
| `resolveTies` (Python `resolve_ties`) | 104 (90 to 120) | 87 (58 to 151) | 8 |
| `resolveTies` (Python `resolve_ties`) and `proveAbsGap` (Python `prove_abs_gap`) 1 | 111 (93 to 157) | 50 (0 to 74) | 1 |

The values are the median over five cell lines of the median difference between three seeds, with the range over the lines.

- `resolveTies` (Python `resolve_ties`) selects the solution with the fewest reactions, and then the one with the lowest reaction identifiers. It lowered the difference in Python and not in MATLAB. The tie-break stops at a time limit in most builds, and the function then warns that the choice is not proven.
- `proveAbsGap` (Python `prove_abs_gap`) solves each step until the score is proven to within the given gap. Together with `resolveTies` (Python `resolve_ties`) it lowered the difference further in Python, to between 0 and 74 reactions, and not in MATLAB. The cause of the difference between the languages was not tested; the settings that differ are listed below.

Neither option makes a model more correct. The options select one of several solutions with the same support by the data.

## MATLAB and Python

A default build in MATLAB and one in Python of the same cell line differed by a median of 127 reactions, which is the difference between two seeds of one toolbox. With a threshold of 1 TPM, the difference was 114 to 153 reactions of about 7300.

Three settings differ and can affect single builds:

- The first solve of a step uses the seed 1 in RAVEN and 1234 in raven-toolbox.
- raven-toolbox uses one thread. RAVEN uses the default number of threads of Gurobi, and one thread in a parallel worker.
- The feasibility tolerance is 1e-8 in RAVEN and 1e-9 in raven-toolbox.

## Scaling of the stoichiometry

`prepINITModel` (Python `prep_init_model`) scales the stoichiometry of the model by default. With `skipScaling` (Python `scale=False`), ftINIT was infeasible for all five cell lines in raven-toolbox with `prove_abs_gap` 1 and the mean of the samples as the reference. An earlier build with the default gaps was feasible without scaling and took longer. RAVEN was not tested without scaling.

## Free solvers

ftINIT runs on Human-GEM with HiGHS and with GLPK 5.0, without a Gurobi licence.

| Solver | Expression reference | Cell lines | Reactions that differ from the Gurobi model (median) |
|---|---|---|---|
| HiGHS | mean of the samples | 5 | 171 |
| HiGHS | 1 TPM | 5 | 143 |
| GLPK 5.0 | mean of the samples | 5 | 114 |
| GLPK 5.0 | 1 TPM | 5 | 136 |

The builds used raven-toolbox. With the mean as the reference, HiGHS differed from Gurobi by 142 to 275 reactions, which is more than the difference between two seeds of Gurobi (93 to 151), and GLPK by 111 to 141. Each value is the median over three Gurobi builds of a cell line. All ten builds of each solver ended with a model. HiGHS stopped at the time limit of a step in some builds and returned the best solution found, with a warning.

GLPK warns that it rarely solves a genome-scale MILP in reasonable time. HiGHS is the default solver when Gurobi is not installed ([Solvers and configuration](../../guide/solvers.md)).

## Recommendations

- Report the seed, the solver and the version with a model.
- Conclusions about single reactions or genes need several builds with different seeds. In raven-toolbox, this is the option `seed` of `ftinit`. `ftINIT` of RAVEN has no option for the seed.
- Use `resolve_ties` and `prove_abs_gap` in raven-toolbox when a build has to be repeated with the smallest difference.

## Limits

One template (Human-GEM 2.2.0), five cell lines and three seeds. Different versions of Gurobi were not compared. The free solvers were run in raven-toolbox with the default time limits.

## Set-up

The five cell lines of Hart et al. 2015 with the mean over the samples as the expression reference, series `1+1` and the essential tasks. RAVEN `afd962d` ran with Gurobi 12.0.3 and its default number of threads, and raven-toolbox `ccddaa5` with Gurobi 13.0.1 and one thread. With `proveAbsGap` 1 the time limit was 900 s per solve; in RAVEN, the limit was set in the steps from `getINITSteps`, because `proveAbsGap` used the limit of the first run of a step in this version. The current version uses the longest limit of the step. The seeds were 1, 7 and 1234, set in a modified copy of RAVEN for MATLAB. The scripts are in [`scripts/parameter_tuning/init/`](https://github.com/CompMetEng/raven-docs/tree/develop/scripts/parameter_tuning/init). The builds with the free solvers used highspy 1.16.1 and GLPK 5.0 with the default time limits and gaps, as did the Gurobi builds with the mean that they are compared with. The Gurobi builds with 1 TPM used `resolve_ties` and `prove_abs_gap` 1.
