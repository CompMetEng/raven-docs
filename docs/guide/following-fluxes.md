# Following a flux through the network

An FBA solution is a list with one flux per reaction. Two functions show how these fluxes connect: the path by which the flux of one reaction reaches another, and the reactions that supply or use the metabolites of a reaction.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `traceFluxPath` | `trace_flux_path` | find the main path between two reactions |
| `walkFluxes` | `FluxWalker`, `walk_fluxes` | go from a reaction to its neighbours |

## Setup

The model is `yeast-GEM.yml` from [`docs/data/`](../data/README.md) with its aerobic glucose medium. The solution is parsimonious ([Parsimonious solution](fba.md#parsimonious-solution)), because an ordinary optimum can contain loops, and a path can then run through a loop.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('yeast-GEM.yml');
sol = solveLP(model, 'minFlux', 1);
fprintf('growth: %.4f /h\n', sol.x(getIndexes(model, 'r_2111', 'rxns')));
```

```text
growth: 0.0809 /h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.flux_analysis import pfba
from raven_toolbox.io import read_yaml_model

model = read_yaml_model("yeast-GEM.yml")
solution = pfba(model)
print(f"growth: {solution.fluxes['r_2111']:.4f} /h")
```

```text
growth: 0.0809 /h
```
:::
::::

## Path between two reactions

`traceFluxPath` (Python `trace_flux_path`) starts at the products of the first reaction and follows them to the second. The example goes from hexokinase (`r_0534`) to pyruvate kinase (`r_0962`).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[path, mets, fraction] = traceFluxPath(model, sol.x, 'r_0534', 'r_0962', ...
    'verbose', false);
names = model.rxnNames(getIndexes(model, path, 'rxns'));
fprintf('%s\n', names{:});
fprintf('fraction: %.3f\n', fraction);
```

```text
hexokinase (D-glucose:ATP)
glucose-6-phosphate isomerase
phosphofructokinase
fructose-bisphosphate aldolase
glyceraldehyde-3-phosphate dehydrogenase
phosphoglycerate kinase
phosphoglycerate mutase
enolase
pyruvate kinase
fraction: 0.269
```

`mets` holds the metabolite that connects each reaction to the next. Without `'verbose', false`, the function prints the path with the share at each metabolite.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.analysis import trace_flux_path

path = trace_flux_path(model, solution.fluxes, "r_0534", "r_0962")
for rxn_id in path.reactions:
    print(model.reactions.get_by_id(rxn_id).name)
print(f"fraction: {path.cumulative_fraction:.3f}")
```

```text
hexokinase (D-glucose:ATP)
glucose-6-phosphate isomerase
phosphofructokinase
fructose-bisphosphate aldolase
glyceraldehyde-3-phosphate dehydrogenase
phosphoglycerate kinase
phosphoglycerate mutase
enolase
pyruvate kinase
fraction: 0.269
```

`path.metabolites` holds the metabolite that connects each reaction to the next. `print_flux_path` takes the same arguments and prints the path.
:::
::::

The result is the path with the largest fraction. The other paths, such as the one through the pentose phosphate pathway, are not returned.

## Meaning of the fraction

At each metabolite, the flux is divided over all reactions that consume it, in proportion to the amount that each consumes (the stoichiometric coefficient times the flux). The fraction of a path is the product of these shares. The example calculates the first share, for glucose 6-phosphate.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
met = getIndexes(model, mets{1}, 'mets');
use = -full(model.S(met, :))' .* sol.x;      % positive for consumption
use(use < 1e-8) = 0;
[~, order] = sort(use, 'descend');
for i = 1:3
    fprintf('%4.0f %%  %s\n', 100*use(order(i))/sum(use), model.rxnNames{order(i)});
end
```

```text
  50 %  glucose 6-phosphate dehydrogenase
  36 %  glucose-6-phosphate isomerase
  12 %  phosphoglucomutase
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
met = model.metabolites.get_by_id(path.metabolites[0])
use = {rxn: -rxn.metabolites[met] * solution.fluxes[rxn.id] for rxn in met.reactions}
use = {rxn: value for rxn, value in use.items() if value > 1e-8}
for rxn in sorted(use, key=use.get, reverse=True)[:3]:
    print(f"{100 * use[rxn] / sum(use.values()):4.0f} %  {rxn.name}")
```

```text
  50 %  glucose 6-phosphate dehydrogenase
  36 %  glucose-6-phosphate isomerase
  12 %  phosphoglucomutase
```
:::
::::

The fraction describes one path in one flux distribution. It gets smaller with every branch point on the path, so a small fraction does not mean that the second reaction depends little on the first. The flux that reaches the second reaction by other paths is not counted. The proportional division is a convention for the calculation and cannot be measured.

## Cofactors

A fixed list of cofactors and small molecules, such as ATP, NADH, water and CO₂, is left out of the search by default, because a path through ATP connects almost any two reactions. `traceMaterial` (Python `trace_material`) set to `false` includes them, `excludeMets` (Python `exclude_mets`) leaves out further metabolites, and `carbonOnly` (Python `carbon_only`) keeps only metabolites with carbon in their formula. The next search goes from cytochrome c oxidase (`r_0438`) to ATP synthase (`r_0226`), which are connected by protons.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
for traceMaterial = [true false]
    path = traceFluxPath(model, sol.x, 'r_0438', 'r_0226', ...
        'traceMaterial', traceMaterial, 'verbose', false);
    fprintf('traceMaterial %d: %d reactions\n', traceMaterial, numel(path));
end
```

```text
traceMaterial 1: 0 reactions
traceMaterial 0: 2 reactions
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
for trace_material in (True, False):
    path = trace_flux_path(model, solution.fluxes, "r_0438", "r_0226",
                           trace_material=trace_material)
    print(f"trace_material {trace_material}: {len(path.reactions)} reactions")
```

```text
trace_material True: 0 reactions
trace_material False: 2 reactions
```
:::
::::

## Neighbours of a reaction

`walkFluxes` (Python `walk_fluxes`) shows one reaction with the active reactions that share a metabolite with it, grouped by metabolite. Entering the number of a neighbour moves to that reaction, `b` goes back and `q` stops. The example starts at phosphofructokinase (`r_0886`).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->
```matlab
walkFluxes(model, sol.x, 'r_0886', 'maxPerMet', 3)
```

```text
====================================================================
  [r_0886]  phosphofructokinase
  flux: +0.613865
  ATP[c] + D-fructose 6-phosphate[c] => ADP[c] + D-fructose 1,6-bisphosphate[c] + H+[c]
  genes: YGR240C and YMR205C
====================================================================

  ADP  [produced, 0.6139]
    1. r_1110             +6.652  consumes  ADP/ATP transporter
    2. r_0892             +1.367  consumes  phosphoglycerate kinase
    3. r_0962             +1.241  consumes  pyruvate kinase

...

  D-fructose 1,6-bisphosphate  [produced, 0.6139]
    4. r_0450            +0.6139  consumes  fructose-bisphosphate ald...

  D-fructose 6-phosphate  [consumed, 0.6139]
    5. r_0467            +0.3639  produces  glucose-6-phosphate isome...
    6. r_1048            +0.1679  produces  transaldolase
    7. r_1050            +0.1408  produces  transketolase 2

...

  1-10: step to reaction   b: go back   q: quit
```

The output is shortened. The function reads from the command window, so it stops with an error in a script that runs with `matlab -batch`. This block is not part of the weekly check of the examples.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.analysis import FluxWalker

walker = FluxWalker(model, solution.fluxes, "r_0886", max_per_met=3)
for group in walker.groups:
    if group.name.startswith("D-fructose"):
        print(f"{group.name} ({group.role})")
        for neighbour in group.neighbors:
            print(f"  {neighbour.number}. {neighbour.role} {abs(neighbour.flux):.3f}  {neighbour.name}")
```

```text
D-fructose 1,6-bisphosphate (produced)
  4. consumes 0.614  fructose-bisphosphate aldolase
D-fructose 6-phosphate (consumed)
  5. produces 0.364  glucose-6-phosphate isomerase
  6. produces 0.168  transaldolase
  7. produces 0.141  transketolase 2
```

`FluxWalker` gives the same view without a prompt, for a script or a notebook. `walker.step(n)` moves to neighbour `n`, and `walker.back()` returns. The numbers start at 4, because the example leaves out the neighbours of ADP. `walk_fluxes(model, solution.fluxes, "r_0886")` starts the interactive version in a terminal.
:::
::::

:::{admonition} Troubleshooting
:class: warning

- The path is empty and the fraction is 0. The search goes forward only, from the products of the first reaction. Swap the two reactions, check that both carry flux, or include the cofactors with `traceMaterial` (Python `trace_material`).
- The path contains an unexpected detour. A metabolite with many consumers that is not on the list of cofactors can connect distant reactions. `excludeMets` (Python `exclude_mets`) leaves it out.
- The path differs between solvers or after a small change of the model. Several flux distributions can have the same growth rate and the same total flux, and the path belongs to one of them ([Flux variability and alternative optima](fva.md)).
:::

## See also

- [Simulating growth with FBA](fba.md): the solution that these functions read.
- [Comparing two solutions](fba.md#comparing-two-solutions): the reactions that change between two conditions.
- [Flux variability and alternative optima](fva.md): which fluxes the model determines uniquely.
