# Settings of the analysis functions

The defaults of FSEOF, OptKnock, the search for blocked reactions and sampling with random objectives were compared with a finer setting, an exact calculation or another solver. All of them are kept. `runDynamicFBA` has no default time step. `runSimpleOptKnock` and `runDynamicFBA` are functions of RAVEN; raven-toolbox has no counterpart.

| Function | Setting | Result |
|---|---|---|
| `FSEOF` (Python `fseof`) | 10 levels | At least 98 % of the targets are those of a scan with 50 levels |
| `runSimpleOptKnock` (RAVEN only) | `minGrowth` 0.05 per hour | The best design was the same with 5, 10 and 20 % of the maximal growth |
| `runDynamicFBA` (RAVEN only) | time step | 2 % of the doubling time gives an error below 1 % of the doubling time |
| `haveFlux` | `cutOff` 1e-6 | No working reaction was called blocked in five models |
| `randomSampling` (Python `random_sampling`), method `randomObjective` (Python `random_objective`) | bounds replaced by infinity | No sample had a loop in three models |

## FSEOF

The scan forces an increasing flux to the product and selects the reactions whose flux follows it. Five cases were tested: succinate, ethanol and L-lactate in iML1515, succinate and 2-phenylethanol in yeast-GEM. The percentages are the shared targets among all targets of the two scans.

- 10 and 50 levels shared 98 to 100 % of the targets, in both toolboxes.
- Gurobi and HiGHS shared 92 to 99 %. The others come from flux distributions with the same total flux, so a second solver shows which targets depend on that choice.
- RAVEN and raven-toolbox shared 96 to 99 %.

The cut-offs `coefficient` and `corrThreshold` (Python `max_fraction` and `correlation_threshold`) define what counts as a target. No data select their values.

## OptKnock

`runSimpleOptKnock` ignores designs that grow slower than `minGrowth`. The default of 0.05 per hour was 6 to 32 % of the maximal growth in the test cases. The best design was the same with a limit of 5, 10 and 20 % of the maximal growth in nine cases: one deletion in *E. coli* core, iML1515 and yeast-GEM with two products each, and two deletions in *E. coli* core with two products and iML1515 with succinate. In yeast-GEM, the limit of 20 % left three of the eight designs that 5 % gave, among them the best one for each product. No single deletion gave a design for ethanol in ecYeastGEM.

For a model that grows slower than about 0.1 per hour, the default is more than half of the maximal growth, and a fraction can be given instead:

```matlab
sol = solveLP(model);
out = runSimpleOptKnock(model, targetRxn, biomassRxn, 'minGrowth', 0.1*abs(sol.f));
```

## Dynamic FBA

The error comes from the step in which the substrate runs out. For *E. coli* core on glucose, the time of depletion was compared with the exact solution for exponential growth. With two inocula of 0.01 and 0.1 g/L, a step of 0.0156 h (2 % of the doubling time of 0.79 h) was the largest with an error below 1 % of the doubling time for both. The final biomass was then within 0.03 %.

## Blocked reactions

Whether a reaction can carry flux at all follows from the directions of the reactions and does not depend on a cut-off. This exact result was compared with `haveFlux` at the default cut-off, after the bounds are widened as `simplifyModel` does.

| Model | Reactions | Blocked | Working reactions called blocked | Blocked reactions called open |
|---|---|---|---|---|
| iML1515 | 2712 | 986 | 0 | 18 |
| yeast-GEM | 4105 | 1302 | 0 | 17 |
| ecYeastGEM | 8010 | 1483 | 0 | 17 |
| Human-GEM | 12677 | 1521 | 0 | 0 |
| Draft for *K. lactis* | 3976 | 1687 | 0 | 0 |

Cut-offs from 1e-8 to 1e-5 also called no working reaction blocked. The reactions in the last column stay in the model and have no effect on a solution. `remove_no_flux_reactions` of raven-toolbox found the same reactions as RAVEN in all five models, with a solver tolerance of 1e-7 and of 1e-9.

## Random objectives

The method maximises random combinations of reactions. A sample can then have a loop: a flux that circulates without exchange. The table has the percentage of samples with a loop in RAVEN, as the range over runs of 200 samples with different seeds, 2 or 5 objectives and two rules for the eligible reactions.

| `replaceBoundsWithInf` | `minFlux` | *E. coli* core | yeast-GEM | Human-GEM 2.2.0 |
|---|---|---|---|---|
| true (default) | false (default) | 0 | 0 | 0 |
| true | true | 0 | 0 | 0 |
| false | true | 0 to 3 | 0 to 36.5 | 0 to 60.5 |
| false | false | 41 to 66 | 100 | 100 |

raven-toolbox with its defaults also had no sample with a loop in the three models, in three runs each. In Human-GEM, 0.5 to 3 % of the samples of both toolboxes had a flux at the largest bound without a loop.

## Limits

- OptKnock with two deletions was not finished for yeast-GEM and ecYeastGEM, and Human-GEM was not run.
- Dynamic FBA was tested on one model and one substrate.
- The setting `replace_max_bound` of raven-toolbox was tested at its default only.

## Set-up

RAVEN `afd962d` and raven-toolbox `ccddaa5` or later with Gurobi, and HiGHS where stated. The draft for *K. lactis* is a homology draft from yeast-GEM. The scripts are in [`scripts/parameter_tuning/analysis/`](https://github.com/CompMetEng/raven-docs/tree/develop/scripts/parameter_tuning/analysis).
