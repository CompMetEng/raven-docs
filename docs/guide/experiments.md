# Comparing a model with measured conditions

A model is tested against an experiment by setting what the experiment controlled, solving the model, and comparing what it predicts with what was measured. The experiments functions do this for a set of conditions, each with a measured growth rate and measured exchange fluxes, and reduce the comparison to one number. That number, the distance, is what a calibration minimises, for example the tuning of *k*{sub}`cat` values in an enzyme-constrained model, and it is also a way to compare two versions of a model.

Two kinds of conditions are scored. A **flux condition** limits the uptake of the carbon source to its measured rate, and the growth rate and the measured exchange fluxes of the model are compared with the measurements. A **maximum-growth condition** leaves the uptake of the carbon source unlimited, and only the maximal growth rate of the model is compared with the measured growth rate. The two kinds are stored in two files with the same layout.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `loadFluxData` | `load_flux_data` | read one file of measured conditions |
| `loadExperimentData` | `load_experiment_data` | read the three data files of a folder |
| `applyFluxDataConstraints` | `apply_flux_data_constraints` | constrain a model to one condition |
| `simulateConditions` | `simulate_conditions` | solve the model for every condition |
| `computeCarbonWeights` | `compute_carbon_weights` | put growth and exchange fluxes on one carbon scale |
| `datasetRmse` | `dataset_rmse` | the distance of the conditions of one kind, flux or maximum-growth |
| `experimentDistance` | `experiment_distance` | the distance of the flux and the maximum-growth conditions of a folder, combined |

## Setup

The model is `yeast-GEM.yml` from [`docs/data/`](../data/README.md). `fluxData.tsv` and `zeroFlux.tsv` are in the same directory, and the examples read the folder `.`, the current directory.

A data folder holds up to three files, and each is optional:

| File | Content |
|---|---|
| `fluxData.tsv` | flux conditions: a measured growth rate and measured exchange fluxes, with the uptake of the carbon source limited to the measured rate |
| `maxGrowth.tsv` | maximum-growth conditions: one carbon source each, simulated with the uptake fully open, and only the growth rate compared |
| `zeroFlux.tsv` | reactions that carry no flux in any condition, one reaction id per line below the header `Rxns` |

`fluxData.tsv` and `maxGrowth.tsv` have the same layout, a tab-delimited file with one row per condition:

- `Condition` is the name of the carbon source. The exchange column with the same metabolite name is the carbon source of the row, and a name can occur in several rows.
- `Ptot` is the total protein content in g/gDW and `grRate` the growth rate in 1/h. `Ptot` is empty (`NaN`) when it was not measured.
- One column per exchange reaction, with the header `<metabolite> (<reaction id>)`, holds the flux in mmol/gDW/h. An uptake is negative and an excretion is positive. `NaN` means that the flux was not measured, and `-1000` or `1000` means an uptake or an excretion that is not limited. Use `-1000` for the carbon source in `maxGrowth.tsv`. In `fluxData.tsv` write `NaN` for a flux that was not measured. The distance leaves out `NaN`, `-1000` and `1000`.
- `weight` is optional and is the weight of the condition in the distance. A condition with the weight 0 is left out of the simulation and of the distance. Its value in the result is `NaN`, and a file in which every condition has the weight 0 has the distance `NaN`. The `Condition` of such a row need not match an exchange column, so a row that another step reads, such as a standard condition, can stay in the file. Without the column every condition has the weight 1.
- `source` is optional and is a free text that says where the row comes from.

The conditions of `maxGrowth.tsv` are simulated with the uptake of the carbon source opened to `-1000`, and only the growth rate is compared. In a model where nothing besides the uptake limits growth, that gives a growth rate without biological meaning, so the file is for models in which something else limits growth, such as the enzyme capacity of an enzyme-constrained model. The examples on this page use `fluxData.tsv` and `zeroFlux.tsv`.

The example file has three conditions:

```text title="fluxData.tsv"
Condition	Ptot	grRate	glucose (r_1714)	oxygen (r_1992)	carbon dioxide (r_1672)	ethanol (r_1761)	weight	source
glucose	NaN	0.80	-10.0	-24.0	26.0	0.0	1	written for this guide
glucose	NaN	0.30	-10.0	0.0	18.0	17.0	1	written for this guide
ethanol	NaN	0.55	NaN	-35.0	16.0	-20.0	1	written for this guide
```

The values are written for this guide and are not measurements. The second row has an oxygen flux of exactly 0, which marks an anaerobic condition. `zeroFlux.tsv` lists the acetate exchange `r_1634` and the glycerol exchange `r_1808`.

## Load the data

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('yeast-GEM.yml');
experimentData = loadExperimentData('.');
fluxData = experimentData.fluxData;
for i = 1:numel(fluxData.conds)
    fprintf('%-8s growth %.2f /h, weight %d\n', fluxData.conds{i}, ...
        fluxData.grRate(i), fluxData.weight(i));
end
fprintf('zero-flux reactions: %s\n', strjoin(experimentData.zeroFlux, ', '));
if isempty(experimentData.maxGrowth)
    disp('maximum-growth conditions: none');
end
```

```text
glucose  growth 0.80 /h, weight 1
glucose  growth 0.30 /h, weight 1
ethanol  growth 0.55 /h, weight 1
zero-flux reactions: r_1634, r_1808
maximum-growth conditions: none
```

`loadExperimentData` returns a struct with the field `fluxData` for the flux conditions of `fluxData.tsv`, `maxGrowth` for the maximum-growth conditions of `maxGrowth.tsv` and `zeroFlux` for the reactions of `zeroFlux.tsv`. A file that is not in the folder gives `[]`, or an empty cell array for `zeroFlux`. `loadFluxData` reads one file and returns the struct of its conditions: `conds`, `Ptot`, `grRate`, `exchFluxes` (conditions in rows), `exchMets` and `exchRxnIDs`, and `weight` and `source` when the file has the columns.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.experiments import (
    apply_flux_data_constraints, compute_carbon_weights, experiment_distance,
    load_experiment_data, simulate_conditions,
)
from raven_toolbox.io import read_yaml_model

model = read_yaml_model("yeast-GEM.yml")
data = load_experiment_data(".")
flux = data.flux_data
for name, growth, weight in zip(flux.conds, flux.gr_rate, flux.weight):
    print(f"{name:<8} growth {growth:.2f} /h, weight {weight:.0f}")
print("zero-flux reactions:", ", ".join(data.zero_flux))
print("maximum-growth conditions:", data.max_growth)
```

```text
glucose  growth 0.80 /h, weight 1
glucose  growth 0.30 /h, weight 1
ethanol  growth 0.55 /h, weight 1
zero-flux reactions: r_1634, r_1808
maximum-growth conditions: None
```

`load_experiment_data` returns an `ExperimentData` with the attribute `flux_data` for the flux conditions of `fluxData.tsv`, `max_growth` for the maximum-growth conditions of `maxGrowth.tsv` and `zero_flux` for the reactions of `zeroFlux.tsv`. A file that is not in the folder gives `None`, or an empty list for `zero_flux`. `load_flux_data` reads one file and returns a `FluxData`: `conds`, `p_tot`, `gr_rate`, `exch_fluxes` (conditions in rows), `exch_mets` and `exch_rxn_ids`, and `weight` and `source`, which are `None` when the file lacks the columns.
:::
::::

## Solve every condition

`simulateConditions` (Python `simulate_conditions`) solves the model once for each condition of one file, flux conditions or maximum-growth conditions, and records the growth rate and the fluxes that are compared with the measurements. The steps for each condition with a weight other than 0 are:

1. close the uptake of every carbon source that is the `Condition` of a row with a weight other than 0. A carbon source that is open in the model and occurs in no such row stays open, so close it in the model before the simulation;
2. open the carbon source of the condition: its lower bound becomes the measured uptake when the argument `constrain` is true (flux conditions), or `-1000` when it is false (maximum-growth conditions, which ask for the best growth on the carbon source);
3. make the model anaerobic when the oxygen flux of the condition is exactly 0 and a function for it is given, and change the protein content of the model when `Ptot` is given and not 0 and a function for it is given;
4. solve, and record the growth rate, the flux of every measured exchange and the flux of every reaction in the zero-flux list, except the carbon source of the condition.

The model must have growth as its objective, because the function solves each condition with the objective of the model. The warning `simulateConditions:objectiveNotGrowth` (Python `UserWarning`) appears when the objective is another one. `setParam(model, 'obj', 'r_2111', 1)` (Python `model.objective = "r_2111"`) sets it.

The changes are made on a model that is restored afterwards. What makes a model anaerobic, and how the protein content is changed, depend on the organism, so the functions that do it have no default and are passed as the arguments `makeAnaerobic` (Python `make_anaerobic`) and `changeProteinBiomass` (Python `change_protein_biomass`). Here the anaerobic condition file of [Growth media and conditions](media.md) is applied. A third function, the argument `optimize`, replaces the solve. It defaults to `solveLP` (Python `model.optimize()`).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
makeAnaerobic = @(m) applyCondition(m, 'anaerobic.yml');
sims = simulateConditions(model, fluxData, true, experimentData.zeroFlux, 'r_2111', ...
    'makeAnaerobic', makeAnaerobic);
for i = 1:numel(sims)
    fprintf('%-8s growth %.3f /h, glycerol %.2f\n', fluxData.conds{i}, ...
        sims(i).growth, sims(i).blockFluxes(strcmp(sims(i).blockRxnIDs, 'r_1808')));
end
```

```text
glucose  growth 0.837 /h, glycerol 0.00
glucose  growth 0.161 /h, glycerol 1.86
ethanol  growth 0.583 /h, glycerol 0.00
```

`sims` is a struct array with one element per condition. Its fields are `feasible`, `skipped`, `growth`, `exchRxnIDs` and `exchFluxes` (the measured exchanges), and `blockRxnIDs` and `blockFluxes` (the zero-flux reactions). The functions that make the model anaerobic and change its protein content take a model and return a model.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.conditions import apply_condition

def make_anaerobic(m):
    apply_condition(m, "anaerobic.yml")

sims = simulate_conditions(
    model, flux, constrain=True, zero_flux_rxns=data.zero_flux,
    bio_rxn_id="r_2111", make_anaerobic=make_anaerobic,
)
for name, sim in zip(flux.conds, sims):
    print(f"{name:<8} growth {sim.growth:.3f} /h, glycerol {sim.block_fluxes['r_1808']:.2f}")
```

```text
glucose  growth 0.837 /h, glycerol 0.00
glucose  growth 0.161 /h, glycerol 1.86
ethanol  growth 0.583 /h, glycerol 0.00
```

`sims` is a list of `ConditionSimResult`, one per condition, with the attributes `feasible`, `skipped`, `growth`, `exch_fluxes` and `block_fluxes` (dictionaries keyed by reaction id). The functions that make the model anaerobic and change its protein content take a model and change it in place.
:::
::::

The second condition has no oxygen uptake and grows slower than the first. It also secretes glycerol, which is in the zero-flux list, so the distance counts that flux as a deviation from 0. A flux in that list that is simulated at 0, or at 1e-9 at most, is left out of the distance, so that a correct prediction does not lower the error.

## The distance

The growth rate is in 1/h and the exchange fluxes are in mmol/gDW/h, so they are put on one carbon scale. `computeCarbonWeights` (Python `compute_carbon_weights`) gives each exchange reaction the number of carbon atoms of its metabolite. The biomass reaction gets 41, the assumed carbon content of biomass in Cmmol/gDW. A metabolite without carbon, or with a formula that is missing or has parentheses, gets 1.

The value of a condition is the root mean square of the carbon-weighted differences between measured and simulated values: the growth rate, each measured exchange flux, and each zero-flux reaction with a flux other than 0. Values that were not measured are left out, and a condition without any measured value is not part of the distance. A condition that cannot be solved gets the penalty 99. The distance of one file is the sum of the values of the conditions with a weight other than 0, each multiplied by its weight, divided by the number of those conditions. The weights are not normalised, so doubling all weights doubles the distance. `experimentDistance` (Python `experiment_distance`) combines both files as `(flux + w * maxGrowth) / (1 + w)`, where `w` is `maxGrowthWeight` (Python `max_growth_weight`), 1 by default.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
rxnIds = [fluxData.exchRxnIDs(:); experimentData.zeroFlux(:); {'r_2111'}];
carbonWeights = computeCarbonWeights(model, rxnIds, 'r_2111');
fprintf('glucose %g, oxygen %g, growth %g\n', carbonWeights('r_1714'), ...
    carbonWeights('r_1992'), carbonWeights('r_2111'));
[distance, detail] = experimentDistance(experimentData, sims, [], carbonWeights);
fprintf('distance: %.3f\n', distance);
fprintf('per condition: %s\n', mat2str(detail.fluxData', 3));
```

```text
glucose 6, oxygen 1, growth 41
distance: 1.808
per condition: [1.03 3.47 0.926]
```

`computeCarbonWeights` returns a `containers.Map` from reaction id to weight. `experimentDistance` takes the simulation of the flux conditions and the simulation of the maximum-growth conditions, with `[]` for a kind that the folder lacks, and returns the distance and a struct with the value of each condition.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
rxn_ids = [*flux.exch_rxn_ids, *data.zero_flux, "r_2111"]
carbon_weights = compute_carbon_weights(model, rxn_ids, "r_2111")
print(f"glucose {carbon_weights['r_1714']:g}, oxygen {carbon_weights['r_1992']:g}, "
      f"growth {carbon_weights['r_2111']:g}")
distance, detail = experiment_distance(
    data, flux_sims=sims, max_growth_sims=None,
    carbon_weights=carbon_weights,
)
print(f"distance: {distance:.3f}")
print("per condition:", ", ".join(f"{x:.3f}" for x in detail["flux_data"]))
```

```text
glucose 6, oxygen 1, growth 41
distance: 1.808
per condition: 1.030, 3.469, 0.926
```

`compute_carbon_weights` returns a dictionary from reaction id to weight. `experiment_distance` takes the simulation of each kind of condition as a keyword (`flux_sims` and `max_growth_sims`), `None` for a kind that the folder lacks, and returns the distance and a dictionary with the value of each condition under `"flux_data"` and `"max_growth"`.
:::
::::

The distance is in Cmmol/gDW/h, and a smaller value is a better fit. It has no absolute threshold, so it is used to compare models on the same data. The second condition fits worst (3.47). The growth rate (0.161 against 0.30 /h) gives 45 % of its squared error, the glycerol secretion 43 % and ethanol 11 %, so these are the fluxes to examine first.

The evotune functions of GECKO tune *k*{sub}`cat` values by minimising this distance ([Tune *k*{sub}`cat` values with evotune](inv:gecko:std:doc#guide/evotune)). `datasetRmse` (Python `dataset_rmse`) gives the distance of one kind of condition, for example when the folder holds only one file.

## Constrain the model to one condition

This section is not a step of the comparison. `applyFluxDataConstraints` (Python `apply_flux_data_constraints`) sets the measured growth rate and all measured fluxes of one condition as bounds, for example before flux variability analysis or sampling. The condition is chosen by its number or its name. The biomass reaction gets the measured growth rate as its upper bound. An exchange reaction gets the measured flux as one bound and 0 as the other, so it may carry less than the measured flux. A percentage between 0 and 100 instead sets both bounds around the measured flux, with that percentage in total: 10 gives 0.95 and 1.05 times the flux. The argument `cSource` (Python `c_source`) names a carbon source to close first. Without it, a carbon source that is open in the model stays open when its cell in the row is `NaN`. Here that is glucose, so the examples pass `r_1714`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
constrained = applyFluxDataConstraints(model, fluxData, 'r_2111', ...
    'condition', 'ethanol', 'cSource', 'r_1714');
ethanolIdx = getIndexes(constrained, 'r_1761', 'rxns');
fprintf('ethanol bounds: [%g %g]\n', constrained.lb(ethanolIdx), constrained.ub(ethanolIdx));
sol = solveLP(constrained);
fprintf('growth: %.2f /h\n', sol.f);

strict = applyFluxDataConstraints(model, fluxData, 'r_2111', ...
    'condition', 'ethanol', 'cSource', 'r_1714', 'looseStrictFlux', 10);
fprintf('ethanol bounds at 10%%: [%g %g]\n', strict.lb(ethanolIdx), strict.ub(ethanolIdx));
```

```text
ethanol bounds: [-20 0]
growth: 0.55 /h
ethanol bounds at 10%: [-21 -19]
```

The function returns the constrained model and leaves the input unchanged. `'condition'` counts from 1 when it is a number.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
with model:
    apply_flux_data_constraints(
        model, flux, bio_rxn_id="r_2111", condition="ethanol", c_source="r_1714",
    )
    ethanol = model.reactions.get_by_id("r_1761")
    print(f"ethanol bounds: {ethanol.bounds}")
    print(f"growth: {model.slim_optimize():.2f} /h")

with model:
    apply_flux_data_constraints(
        model, flux, bio_rxn_id="r_2111", condition="ethanol", c_source="r_1714",
        loose_strict_flux=10,
    )
    print(f"ethanol bounds at 10%: {ethanol.bounds}")
```

```text
ethanol bounds: (-20.0, 0.0)
growth: 0.55 /h
ethanol bounds at 10%: (-21.0, -19.0)
```

The function changes the model in place, so the call is made inside `with model:` and the bounds are restored when the block ends. `condition` counts from 0 when it is a number.
:::
::::

The measured growth rate is a bound and not a target. The solve returns the highest growth rate that the model reaches within the bounds, which is the measured rate when the model can reach it and lower when it cannot.

:::{admonition} Troubleshooting
:class: warning

- A condition name has no matching exchange column. The error is `simulateConditions:unmatchedCondition` (Python `ValueError`). The name of a condition is the metabolite name in a column header, so a condition `glucose` needs a column `glucose (r_1714)`. Only conditions with a weight other than 0 are matched, so a row that is not part of the distance can have the weight 0.
- An anaerobic row grows on oxygen. A row with an oxygen flux of exactly 0 is made anaerobic only when a function for it is given and the oxygen column has the metabolite name `oxygen`. Python also accepts `dioxygen` and `O2`. Without one the row is solved with the oxygen exchange of the model as it is.
- A condition has the distance 99. The model has no optimal solution for the condition. One possible cause is an uptake of the carbon source that is too small for the maintenance reaction. In MATLAB, an uptake that is written with a positive sign is another cause, and a missing value (`NaN`) gives the error `Invalid set of bounds`. Python raises `ValueError` for both. A measured excretion cannot be the cause, because it is compared and is not set as a bound. Set the uptake of the condition in the model and solve it to see the status.
- The model writes uptake as `=> metabolite`, as smallYeast in [Solvers](solvers.md) does. `simulateConditions` (Python `simulate_conditions`) opens a carbon source by a negative lower bound, so it works only for exchange reactions written as `metabolite <=>`. For another model the simulation gives an error or ignores the measured uptake. Reverse the exchange reactions of the model first.
:::

## See also

- [Simulating growth with FBA](fba.md): the solve that each condition runs.
- [Growth media and conditions](media.md): the condition file that makes the model anaerobic.
- [Solvers and configuration](solvers.md): the solver of a repeated simulation.
