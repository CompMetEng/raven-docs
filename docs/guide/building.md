# Building a model from scratch

A model built by hand needs metabolites, a reaction, a gene association and exchange reactions that let material enter and leave. The same steps test an idea before an automated reconstruction is run.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `addMets` | `Metabolite` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | add metabolites |
| `addRxns` | `add_reactions_from_equations` | add reactions from equation strings |
| `addGenesRaven` | created from the gene rule {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | add genes |
| `addExchangeRxns` | `Model.add_boundary` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | add exchange reactions |
| `copyToComps` | `copy_to_compartment` | copy or move reactions to another compartment |
| `addTransport` | `add_transport_reactions` | add transport reactions between compartments |
| `constructEquations` | `Reaction.reaction` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | read the equations back |

Both toolboxes take a reaction as an equation string and derive the stoichiometry from it, which avoids writing a column of the stoichiometric matrix by hand.

## Setup

[`empty.xml`](../data/empty.xml) is the starter model of RAVEN. It has four metabolites (sucrose, glucose, fructose and water) and one reaction, invertase, which splits sucrose into glucose and fructose. All of them are in one compartment, `e`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = importModel('empty.xml');
fprintf('%d reactions, %d metabolites\n', numel(model.rxns), numel(model.mets));
eqn = constructEquations(model);
fprintf('%s\n', eqn{1});
```

```text
The model contains 0 errors and 1 warnings.

[Warning: The following fields have prefixes removed from all entries. If this is undesired, run importModel with removePrefix as false. Example: importModel('filename.xml',[],false); model.rxns (R_ prefix) model.mets (M_ prefix)]
1 reactions, 4 metabolites
sucrose[e] + H2O[e] => glucose[e] + fructose[e]
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.io import read_sbml_model

model = read_sbml_model("empty.xml")
print(len(model.reactions), "reactions,", len(model.metabolites), "metabolites")
for reaction in model.reactions:
    print(f"  {reaction.id}: {reaction.reaction}")
```

```text
1 reactions, 4 metabolites
  r1: m1 + m4 --> m2 + m3
```
:::
::::

## Adding metabolites

The next reaction is hexokinase, which needs ATP, ADP and glucose-6-phosphate in the model.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
metsToAdd.mets = {'m5', 'm6', 'm7'};
metsToAdd.metNames = {'ATP', 'ADP', 'glucose-6-phosphate'};
metsToAdd.compartments = 'e';
metsToAdd.metFormulas = {'C10H16N5O13P3', 'C10H15N5O10P2', 'C6H13O9P'};
model = addMets(model, metsToAdd);
fprintf('%d metabolites\n', numel(model.mets));
```

```text
7 metabolites
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra import Metabolite

model.add_metabolites([
    Metabolite("m5", name="ATP", formula="C10H16N5O13P3", compartment="e"),
    Metabolite("m6", name="ADP", formula="C10H15N5O10P2", compartment="e"),
    Metabolite("m7", name="glucose-6-phosphate", formula="C6H13O9P", compartment="e"),
])
print(len(model.metabolites), "metabolites")
```

```text
7 metabolites
```
:::
::::

A metabolite is given a formula and a compartment when it is added. Without the formula, the balance of every reaction with this metabolite is undecidable ([Quality control](quality-control.md)).

## Adding a reaction

The equation string is the same in both toolboxes, with `<=>` for a reversible reaction and `=>` for an irreversible reaction.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
rxnsToAdd.rxns = {'HEX1'};
rxnsToAdd.rxnNames = {'hexokinase'};
rxnsToAdd.equations = {'m2 + m5 => m7 + m6'};
rxnsToAdd.grRules = {'YFR053C'};
model = addRxns(model, rxnsToAdd, 'eqnType', 1, 'allowNewGenes', true);

idx = getIndexes(model, 'HEX1', 'rxns');
eqn = constructEquations(model, {'HEX1'});
fprintf('%s\n', eqn{1});
fprintf('bounds: [%g %g], genes: %s\n', model.lb(idx), model.ub(idx), ...
    model.grRules{idx});
```

```text
New genes added to the model:
YFR053C
glucose[e] + ATP[e] => ADP[e] + glucose-6-phosphate[e]
bounds: [0 Inf], genes: YFR053C
```

`eqnType` specifies how the equation is written. The value `1` or `"id"` matches the metabolites against `model.mets`. The value `2` or `"name"` matches against `model.metNames` and uses `compartment` for the location. The value `3` or `"name[comp]"` reads the compartment from the token.

`allowNewGenes` is needed here, because `YFR053C` is not in the model. `allowNewMets` also accepts a string, which becomes the prefix of the generated identifiers. Metabolites added with `addMets` first have more annotation than `addRxns` can infer.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import add_reactions_from_equations

add_reactions_from_equations(model, [
    {
        "id": "HEX1",
        "name": "hexokinase",
        "equation": "m2 + m5 => m7 + m6",
        "gene_reaction_rule": "YFR053C",
    },
], allow_new_genes=True)

hex1 = model.reactions.get_by_id("HEX1")
print(hex1.reaction)
print("bounds:", hex1.bounds, "genes:", hex1.gene_reaction_rule)
```

```text
m2 + m5 --> m6 + m7
bounds: (0.0, 1000.0) genes: YFR053C
```

`allow_new_genes` is needed here, because `YFR053C` is not in the model. A new metabolite needs a compartment, from the argument `compartment` or from a token `name[comp]`. A dictionary can also have the key `bounds`, which holds the bounds of the reaction. `<=>` is reversible, and `-->`, `->` and `=>` are irreversible.
:::
::::

The arrow sets the bounds, so an irreversible reaction needs no bounds, and bounds that are given override the arrow.

`addRxns` (Python `add_reactions_from_equations`) raises an error for a gene or a metabolite that is not in the model, so a mistyped identifier does not create a new entity. `allowNewGenes` and `allowNewMets` (Python `allow_new_genes` and `allow_new_mets`) allow new entities.

:::{difference} The default upper bound is `Inf` in MATLAB and 1000 in Python
RAVEN takes the default from `model.annotation.defaultUB` when the model has this field, and uses `Inf` otherwise. The Python function takes the default upper bound of cobrapy, which is 1000.
:::

## Adding exchanges

Without boundary reactions nothing enters or leaves the model, so there is no net uptake, secretion or growth. Internal cycles can carry flux without boundary reactions ([Flux variability and alternative optima](fva.md#loops-in-flux-ranges)). Under the steady-state assumption, a reaction with a metabolite that occurs in no other reaction is blocked. Exchange reactions form the boundary.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = addExchangeRxns(model, 'both', 'mets', model.mets);
fprintf('%d reactions\n', numel(model.rxns));
```

```text
NOTE: The exchange reactions are assigned to the first compartment
9 reactions
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
for metabolite in list(model.metabolites):
    model.add_boundary(metabolite, type="exchange")

print(len(model.reactions), "reactions")
print(sorted(rxn.id for rxn in model.exchanges))
```

```text
9 reactions
['EX_m1', 'EX_m2', 'EX_m3', 'EX_m4', 'EX_m5', 'EX_m6', 'EX_m7']
```

`add_boundary` determines that `e` is the external compartment. It raises an error when no compartment looks external, and when the metabolite is in a compartment other than the external one. A recognisable name for the external compartment avoids the first error. An exchange built as an ordinary reaction with a single metabolite avoids both. `type="demand"` and `type="sink"` add the other two kinds of boundary reactions, which cobrapy keeps in separate collections.
:::
::::

## Flux check

A solve shows whether the reactions assembled so far carry flux.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = setParam(model, 'obj', 'HEX1', 1);
sol = solveLP(model);
fprintf('HEX1 flux: %.2f\n', sol.x(getIndexes(model, 'HEX1', 'rxns')));
```

```text
HEX1 flux: 1000.00
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
model.objective = "HEX1"
solution = model.optimize()
print(f"HEX1 flux: {solution.fluxes['HEX1']:.2f}")
```

```text
HEX1 flux: 1000.00
```
:::
::::

## ATP yield of a pathway

A pathway is complete when it runs in steady state with nothing else supplied, and its ATP yield is a number that can be compared with the literature. The example extends `empty.xml` to glycolysis and asks how much ATP the model makes from one unit of sucrose.

The reaction `ATPM` hydrolyses ATP and measures the yield. ATP and ADP have no exchange reaction, so the pathway regenerates them, and the largest flux through `ATPM` equals the ATP that the pathway makes. `ATPM` is irreversible, because its reverse would supply ATP without a cost. The exchange reactions are written as equations with metabolites at one end only.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
glycolysis = importModel('empty.xml');
steps = {
    'HEX1',        'glucose + ATP => glucose-6-phosphate + ADP'
    'HEX2',        'fructose + ATP => fructose-6-phosphate + ADP'
    'PGI',         'glucose-6-phosphate <=> fructose-6-phosphate'
    'PFK',         'fructose-6-phosphate + ATP => fructose-1,6-bisphosphate + ADP'
    'FBA',         'fructose-1,6-bisphosphate <=> DHAP + GAP'
    'TPI',         'DHAP <=> GAP'
    'GAPDH',       'GAP + phosphate + NAD+ <=> 1,3-bisphosphoglycerate + NADH'
    'PGK',         '1,3-bisphosphoglycerate + ADP <=> 3-phosphoglycerate + ATP'
    'ENO',         '3-phosphoglycerate <=> PEP + H2O'
    'PYK',         'PEP + ADP => pyruvate + ATP'
    'ATPM',        'ATP + H2O => ADP + phosphate'
    'sucroseIN',   '=> sucrose'
    'waterEX',     'H2O <=>'
    'pyruvateOUT', 'pyruvate =>'};
newRxns = struct('rxns', {steps(:, 1)}, 'equations', {steps(:, 2)});
glycolysis = addRxns(glycolysis, newRxns, 'eqnType', 2, ...
    'compartment', 'e', 'allowNewMets', true);

glycolysis = setParam(glycolysis, 'ub', 'sucroseIN', 1);
glycolysis = setParam(glycolysis, 'obj', 'ATPM', 1);
sol = solveLP(glycolysis);
fprintf('ATP yield: %.1f\n', abs(sol.f));
```

```text
...
ATP yield: 0.0
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
glycolysis = read_sbml_model("empty.xml")
steps = {
    "HEX1": "glucose + ATP => glucose-6-phosphate + ADP",
    "HEX2": "fructose + ATP => fructose-6-phosphate + ADP",
    "PGI": "glucose-6-phosphate <=> fructose-6-phosphate",
    "PFK": "fructose-6-phosphate + ATP => fructose-1,6-bisphosphate + ADP",
    "FBA": "fructose-1,6-bisphosphate <=> DHAP + GAP",
    "TPI": "DHAP <=> GAP",
    "GAPDH": "GAP + phosphate + NAD+ <=> 1,3-bisphosphoglycerate + NADH",
    "PGK": "1,3-bisphosphoglycerate + ADP <=> 3-phosphoglycerate + ATP",
    "ENO": "3-phosphoglycerate <=> PEP + H2O",
    "PYK": "PEP + ADP => pyruvate + ATP",
    "ATPM": "ATP + H2O => ADP + phosphate",
    "sucroseIN": "=> sucrose",
    "waterEX": "H2O <=>",
    "pyruvateOUT": "pyruvate =>",
}
new_rxns = [{"id": id_, "equation": eqn} for id_, eqn in steps.items()]
add_reactions_from_equations(glycolysis, new_rxns, mets_by="name",
                             compartment="e", allow_new_mets=True)

glycolysis.reactions.sucroseIN.upper_bound = 1
glycolysis.objective = "ATPM"
print(f"ATP yield: {abs(glycolysis.slim_optimize()):.1f}")
```

```text
ATP yield: 0.0
```
:::
::::

The yield is zero, although every step of glycolysis is present. `GAPDH` makes NADH from NAD⁺, and no reaction turns NADH into NAD⁺, so in steady state `GAPDH` and the whole pathway carry no flux. Yeast without oxygen regenerates NAD⁺ by making ethanol. Two reactions of that pathway and the export of its products complete the model.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
steps = {
    'PDC',        'pyruvate => acetaldehyde + CO2'
    'ADH',        'acetaldehyde + NADH <=> ethanol + NAD+'
    'co2OUT',     'CO2 =>'
    'ethanolOUT', 'ethanol =>'};
newRxns = struct('rxns', {steps(:, 1)}, 'equations', {steps(:, 2)});
glycolysis = addRxns(glycolysis, newRxns, 'eqnType', 2, ...
    'compartment', 'e', 'allowNewMets', true);
sol = solveLP(glycolysis);
fprintf('ATP yield: %.1f\n', sol.f);
fprintf('ethanol: %.1f\n', sol.x(getIndexes(glycolysis, 'ethanolOUT', 'rxns')));
```

```text
ATP yield: 4.0
ethanol: 4.0
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
steps = {
    "PDC": "pyruvate => acetaldehyde + CO2",
    "ADH": "acetaldehyde + NADH <=> ethanol + NAD+",
    "co2OUT": "CO2 =>",
    "ethanolOUT": "ethanol =>",
}
new_rxns = [{"id": id_, "equation": eqn} for id_, eqn in steps.items()]
add_reactions_from_equations(glycolysis, new_rxns, mets_by="name",
                             compartment="e", allow_new_mets=True)
solution = glycolysis.optimize()
print(f"ATP yield: {solution.objective_value:.1f}")
print(f"ethanol: {solution.fluxes['ethanolOUT']:.1f}")
```

```text
ATP yield: 4.0
ethanol: 4.0
```
:::
::::

One sucrose gives two hexoses, and each hexose gives two ATP and two ethanol, which is the known yield of fermentation. A higher yield points to a reaction that makes ATP or NAD⁺ without a cost, and [Errors hidden by cofactors](quality-control.md#errors-hidden-by-cofactors) shows how such a reaction is found.

## Adding a compartment

All reactions of the example are in the compartment `e`, which also holds the exchange reactions. `copyToComps` (Python `copy_to_compartment`) copies reactions to another compartment and makes the compartment if it is missing. The example moves the pathway to a cytosol, `c`, and leaves the exchange reactions and `r1` (invertase, which yeast secretes) in `e`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
outside = {'r1', 'sucroseIN', 'waterEX', 'pyruvateOUT', 'co2OUT', 'ethanolOUT'};
inside = setdiff(glycolysis.rxns, outside, 'stable');
compartments = copyToComps(glycolysis, 'c', 'rxns', inside, ...
    'deleteOriginal', true, 'compNames', {'cytosol'});
eqn = constructEquations(compartments, {'PYK_c'});
fprintf('%s\n', eqn{1});
sol = solveLP(compartments);
fprintf('ATP yield: %.1f\n', abs(sol.f));
```

```text
ADP[c] + PEP[c] => ATP[c] + pyruvate[c]
ATP yield: 0.0
```

A copy has the id of the original with the compartment as suffix. Without `deleteOriginal`, the original reactions stay in the model.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import copy_to_compartment

outside = {"r1", "sucroseIN", "waterEX", "pyruvateOUT", "co2OUT", "ethanolOUT"}
inside = [rxn.id for rxn in glycolysis.reactions if rxn.id not in outside]
compartments, new_rxns, new_mets = copy_to_compartment(
    glycolysis, inside, "c", target_compartment_name="cytosol", delete_original=True)
print(compartments.reactions.PYK_c.build_reaction_string(use_metabolite_names=True))
compartments.objective = "ATPM_c"
print(f"ATP yield: {abs(compartments.slim_optimize()):.1f}")
```

```text
ADP + PEP --> ATP + pyruvate
ATP yield: 0.0
```

A copy has the id of the original with the compartment as suffix. Without `delete_original=True`, the original reactions stay in the model. The function returns a new model with the ids of the new reactions and metabolites, and `glycolysis` is unchanged.
:::
::::

The yield is zero, because the hexoses do not reach the cytosol and the products do not leave it. `addTransport` (Python `add_transport_reactions`) adds one transport reaction for each metabolite name.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[compartments, transports] = addTransport(compartments, 'e', 'c', ...
    'metNames', {'glucose', 'fructose', 'H2O', 'CO2', 'ethanol'});
eqn = constructEquations(compartments, transports(1));
fprintf('%d transport reactions, the first is %s\n', numel(transports), eqn{1});
sol = solveLP(compartments);
fprintf('ATP yield: %.1f\n', sol.f);
```

```text
No rxns ids with prefix "tr_" currently exist in the model. The first new id will be "tr_0001"
NOTE: The added transport reactions will be added to the first compartment
5 transport reactions, the first is glucose[e] <=> glucose[c]
ATP yield: 4.0
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import add_transport_reactions

transports = add_transport_reactions(
    compartments, "e", "c", ["glucose", "fructose", "H2O", "CO2", "ethanol"])
print(f"{len(transports)} transport reactions, the first is",
      transports[0].reaction)
print(f"ATP yield: {compartments.slim_optimize():.1f}")
```

```text
5 transport reactions, the first is m2 <=> m2_c
ATP yield: 4.0
```

`m2` is glucose, and its copy in the cytosol has the suffix `_c`.
:::
::::

The yield is the same as in one compartment. The transport reactions are reversible, have no gene and cost no energy. A transporter that uses ATP or a proton gradient changes the yield, so it is added as a reaction with its own equation. Without a list of names, a transport reaction is added for every metabolite that is in both compartments, which connects them completely, cofactors included.

:::{admonition} Troubleshooting
:class: warning

- An unexpected gene or metabolite is in the model. With `allowNewGenes` or `allowNewMets` (Python `allow_new_genes` or `allow_new_mets`), a typo in a gene rule or an equation creates a new entity. Leave these options out once everything is defined.
- The model has no exchange reactions. Nothing is taken up or secreted, so growth is zero and no error explains it.
- The model has no external compartment. In Python, `add_boundary` cannot determine one and raises an error. In MATLAB, `addExchangeRxns` adds exchange reactions for internal metabolites without a warning, which opens the model to the uptake and secretion of intermediates.
:::

## See also

- [Editing an existing model](editing.md): changing the contents of a model.
- [Quality control](quality-control.md): checking a model after it is built.
- [Reading and writing models](io.md): saving the model.
