# Installation

RAVEN is available as a MATLAB toolbox and as the Python package raven-toolbox. Both build models for the same workflows, some algorithms differ between them ([Tuned parameter defaults](../tuned-parameters.md)), and the workflow determines which to use.

::::{grid} 1 2 2 2

:::{grid-item-card} RAVEN (MATLAB)
:link: raven
:link-type: doc

Installation of the MATLAB toolbox with the Add-Ons manager, a release download or `git`, and its upgrade and removal.
:::

:::{grid-item-card} raven-toolbox (Python)
:link: python
:link-type: doc

`pip install --pre raven-toolbox`, a development installation, and the upgrade and removal of the package.
:::

::::

## Choosing a solver

Both versions need a linear-programming solver:

| Solver | Licence | Suited to |
|---|---|---|
| HiGHS  | Open source   | The default of RAVEN (MATLAB) and of the MILP functions of raven-toolbox; LP and MILP on models of any size |
| Gurobi | Free academic | Genome-scale models, ftINIT, gap-filling, and in MATLAB the legacy tINIT method (recommended when available) |
| GLPK   | Open source   | Small models, and the fallback of cobrapy |
| SCIP   | Open source   | MILP problems (MATLAB) |

RAVEN (MATLAB) downloads HiGHS the first time that `checkRaven` runs, so the guide examples run without a further installation. raven-toolbox installs `highspy` with the package. In MATLAB, a solver that was selected with `setRavenSolver` is used. When no solver is stored, `checkRaven` tests Gurobi, HiGHS, GLPK, SCIP and the COBRA Toolbox in that order and stores the first one that works, and a solve without a stored solver uses HiGHS. GLPK and SCIP are downloaded when `setRavenSolver` selects them. On a genome-scale model a MILP on GLPK is much slower than on HiGHS or Gurobi and warns in MATLAB (`RAVEN:glpkMILP`) ([Gap-filling](../guide/gap-filling.md)).

In MATLAB, `setRavenSolver('gurobi')` selects the active solver. In raven-toolbox, the solver of a model is configured through cobrapy (`cobra.Configuration`), and the MILP functions take a `backend` argument (default: `"highs"`, or `"gurobi"` for a model on the Gurobi interface).

```{toctree}
:hidden:

raven
python
```
