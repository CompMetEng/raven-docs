# Solver tolerance

The feasibility tolerance of the solver is the error that it accepts in each mass balance. RAVEN sets 1e-8. raven-toolbox sets 1e-9 for the models that it reads and, when it is imported, as the default of cobrapy. Without raven-toolbox, the default of cobrapy is 1e-7.

At 1e-8 and 1e-9, Gurobi and HiGHS gave the same growth rates, flux ranges and gene deletions in five models, and GLPK in four of them. At 1e-7, some essential genes were called dispensable.

| Tolerance | Used for | Wrong gene calls |
|---|---|---|
| 1e-9 | Python with raven-toolbox | 0 |
| 1e-8 | MATLAB | 0 |
| 1e-7 | cobrapy without raven-toolbox | 7 |
| 1e-6 | not used | 9 |

The calls are the sum over five models and three solvers, with 150 gene deletions per model. A call is wrong when it differs from the call of Gurobi at 1e-9 at a growth ratio of 0.01.

The wrong calls concern three genes in yeast-GEM and ecYeastGEM and trace components of the biomass. Without *HEM13* or *HEM15*, yeast makes no haem. The biomass reaction needs so little haem that the accepted error covers the demand, and the model grows.

## Setting in Python

The import of `raven_toolbox` sets the tolerance of the models that are created or read afterwards. A model that was read before keeps its tolerance. A value in `cobra.Configuration()` that differs from 1e-7 is kept, and a value that is set after the import applies to new models and to the models that `cobra.io.read_sbml_model` reads afterwards. `read_yaml_model` and `read_matlab_model` of raven-toolbox set 1e-9 on every model they read, whatever the value in `cobra.Configuration()`. The tolerance of a single model is changed with:

```python
model.tolerance = 1e-9
```

## Limits

- A feasibility tolerance of 1e-9 makes GLPK 5.0 stop with an error on yeast-GEM in RAVEN, which is the reason for 1e-8 there. In raven-toolbox, GLPK solved yeast-GEM at 1e-9.
- GLPK stopped on iJN1463 with a wrong "infeasible" at all four tolerances.
- The gene deletions were 150 random genes per model, so the number of wrong calls in a complete screen is higher.

## Set-up

iML1515, iJN1463, yeast-GEM, ecYeastGEM and Human-GEM 2.2.0 in raven-toolbox `ccddaa5`. Per model: the maximal growth, 150 gene deletions, the flux ranges of 100 reactions at 99.9 % of the maximal growth, and the largest production of each biomass component. In RAVEN, all 907 gene deletions of yeast-GEM were equal with Gurobi, HiGHS and GLPK at 1e-8.
