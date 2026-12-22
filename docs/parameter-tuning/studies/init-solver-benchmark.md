# ftINIT with the free solvers

ftINIT runs on Human-GEM with HiGHS and with GLPK 5.0, without a Gurobi licence. The models of five cell lines differed from the Gurobi model by about as many reactions as two Gurobi builds with different seeds.

| Solver | Expression reference | Cell lines | Reactions that differ from the Gurobi model (median) |
|---|---|---|---|
| HiGHS | mean of the samples | 5 | 171 |
| HiGHS | 1 TPM | 5 | 143 |
| GLPK 5.0 | mean of the samples | 5 | 114 |
| GLPK 5.0 | 1 TPM | 5 | 136 |

The builds used raven-toolbox. For comparison, two Gurobi builds with different seeds differed by a median of 125 reactions ([Reproducibility of ftINIT](ftinit-determinism.md)). All ten builds of each solver ended with a model. HiGHS stopped at the time limit of a step in some builds and returned the best solution found, with a warning.

GLPK warns that it rarely solves a genome-scale MILP in reasonable time. HiGHS is the default solver when Gurobi is not installed ([Solvers and configuration](../../guide/solvers.md)).

## Limits

The free solvers were run in raven-toolbox. The step from the default time limits to shorter ones was not tested.

## Set-up

Human-GEM 2.2.0, the five cell lines of Hart et al. 2015, series `1+1`, the default time limits and gaps, raven-toolbox `ccddaa5`, highspy 1.16.1, GLPK 5.0 and gurobipy 13.0.1.
