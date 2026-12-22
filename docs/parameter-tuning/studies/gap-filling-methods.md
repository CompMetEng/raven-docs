# Comparison of gap-filling methods

The gap-filling functions answer two different questions. `fillGaps` with the algorithm `reference` or `fastLP` (Python: `connect_blocked_reactions` and `fill_gaps_fast_lp`) adds reactions so that blocked reactions can carry flux. `gapFillMILP` (Python: `fill_gaps_milp`) adds reactions so that the model grows.

| Aim | MATLAB | Python | Result in the comparison |
|---|---|---|---|
| Connect blocked reactions with few additions | `fillGaps`, algorithm `reference` | `connect_blocked_reactions` | few additions, nearly all reactions connected |
| Connect as many blocked reactions as possible | `fillGaps`, algorithm `fastLP` | `fill_gaps_fast_lp` | all or nearly all reactions connected, two to three times as many additions as were lost |
| Restore growth with few additions | `gapFillMILP` | `fill_gaps_milp` | few additions; in MATLAB, growth has to be tested afterwards |

## Results

Reactions were removed from curated BiGG models, and each method filled the gaps from a template with the removed and with foreign reactions.

| Method (MATLAB / Python) | Medium | Toolbox | Problems | Without a solution | Connected (%) | Added per lost | Right (%) | Models that grow (%) |
|---|---|---|---|---|---|---|---|---|
| `reference` / `connect_blocked_reactions` | of the model | MATLAB | 64 | 0 | 97 | 1.0 | 57 | 100 |
| `reference` / `connect_blocked_reactions` | of the model | Python | 64 | 0 | 97 | 1.0 | 58 | 100 |
| `reference` / `connect_blocked_reactions` | open | MATLAB | 32 | 0 | 94 | 0.6 | 78 | 100 |
| `reference` / `connect_blocked_reactions` | open | Python | 32 | 0 | 94 | 0.6 | 79 | 100 |
| `fastLP` / `fill_gaps_fast_lp` | of the model | MATLAB | 64 | 0 | 99 | 2.4 | 34 | 98 |
| `fastLP` / `fill_gaps_fast_lp` | of the model | Python | 64 | 0 | 100 | 2.5 | 33 | 100 |
| `fastLP` / `fill_gaps_fast_lp` | open | MATLAB | 32 | 0 | 100 | 2.2 | 37 | 100 |
| `fastLP` / `fill_gaps_fast_lp` | open | Python | 32 | 0 | 100 | 2.2 | 37 | 100 |
| `gapFillMILP` / `fill_gaps_milp` | of the model | MATLAB | 56 | 0 | 73 | 0.3 | 92 | 84 |
| `gapFillMILP` / `fill_gaps_milp` | of the model | Python | 56 | 0 | 67 | 0.3 | 94 | 66 |
| `gapFillMILP` / `fill_gaps_milp` | open | MATLAB | 32 | 0 | 64 | 0.1 | 94 | 100 |
| `gapFillMILP` / `fill_gaps_milp` | open | Python | 32 | 0 | 58 | 0.1 | 95 | 94 |

"Connected" is the fraction of the reactions that can be rescued and carry flux in the filled model. "Added per lost" is the number of added reactions divided by the number of removed ones, and "right" is the fraction of the added reactions that had been removed. Random reactions of the same number connected 2 %. One of the eight models does not grow on its own medium, which leaves 56 of the 64 problems for the methods that restore growth.

## Blocked reactions on a growth medium

`fillGaps` with `reference` and `connect_blocked_reactions` call a reaction blocked when its largest flux is below 1. On a medium with an uptake of 1 to 10 mmol/gDW/h, many working reactions are below this value. The functions therefore multiply every bound that allows flux by 1000, up to 1000 or the largest bound of the model, while they select the reactions. The returned model has the bounds of the draft and of the template.

The table has the reactions that a cut-off wrongly calls blocked when it is applied to the bounds as they are, as `haveFlux(model, cutOff)` does.

| Cut-off | Wrongly called blocked, mean of 17 models | Worst model |
|---|---|---|
| 1 | 21.4 % | 48.1 % |
| 0.1 | 12.3 % | 37.5 % |
| 0.001 | 5.6 % | 20.4 % |
| 1e-6 (default of `haveFlux`) | 0.0 % | 0.4 % |

A bound of 0 stays 0. A draft without uptake reactions for its nutrients has every reaction blocked that depends on them, so the uptake reactions are added or opened first.

## Growth

`fill_gaps_milp` tests the filled model and returns the status `not_restored` when it does not grow. `gapFillMILP` does not test it, so the growth has to be calculated with `solveLP`. A selected set can fail because the demand for a trace component of the biomass is smaller than the flux that the integer tolerance of the solver allows through a reaction that is not selected.

## Limits

- Eight BiGG models of bacteria and yeast, with 5 % of the working reactions removed.
- The foreign reactions are random reactions of BiGG in the compartments of the model, as many as the model has reactions. The fraction of right additions depends on the size of the template.
- Reactions that cannot carry flux in the curated model were not counted.

## Set-up

The models are iML1515, iYO844, iMM904, iJN1463, iEK1008, iHN637, iCN900 and iIT341. Reactions were removed at random, or as the reactions that a random set of deleted genes disables, with four replicates each. The models had their own medium, or all exchange reactions open. RAVEN `72e81e5` and raven-toolbox `e515990` with Gurobi received the same problems. The scripts are in [`scripts/parameter_tuning/gapfilling/`](https://github.com/CompMetEng/raven-docs/tree/develop/scripts/parameter_tuning/gapfilling).
