# Quality control

A model that loads and solves can be wrong. Four checks come before a result is trusted: the structure is sound, the reactions balance, no part of the network is disconnected, and the model cannot make mass from nothing. Two more find duplicate reactions and gene rules in an unusual form.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `checkModelStruct` | `check_model` | structural problems |
| `getElementalBalance` | `get_elemental_balance` | mass balance of each reaction |
| `haveFlux` | `find_blocked_reactions` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | reactions that can (MATLAB) or cannot (Python) carry flux under the current bounds |
| `canExchange` | `gap_report` | metabolites that the model can make or consume with its medium |
| `findLeakMetabolite` | `find_leak_metabolite`, `gap_report` | mass produced from nothing |
| `gapReport` | `gap_report` | one summary of the gaps |
| `findDuplicateRxns` | `find_duplicate_reactions` | reactions with the same stoichiometry |
| `findPotentialErrors` | `find_non_dnf_grrules` | gene rules that are not a list of alternative complexes |
| `addRxns` | `add_reactions_from_equations` | temporary reactions for the test of the cofactors |

## Setup

`smallYeastBad.yml` is the small yeast model of this guide with deliberate errors, which the checks detect.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('smallYeastBad.yml');
good = readYAMLmodel('smallYeast.yml');
fprintf('%d reactions, %d metabolites\n', numel(model.rxns), numel(model.mets));
```

```text
54 reactions, 52 metabolites
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model

model = read_yaml_model("smallYeastBad.yml")
good = read_yaml_model("smallYeast.yml")
print(len(model.reactions), "reactions,", len(model.metabolites), "metabolites")
```

```text
54 reactions, 52 metabolites
```
:::
::::

## Structural soundness

The first pass checks the model as a data structure: metabolites that no reaction uses, reactions without metabolites, genes that nothing refers to and a missing objective. The two validators check different lists, so their counts differ. [Model structure and identifiers](model-structure.md) describes what each covers.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
issues = checkModelStruct(model, 'throwErrors', false);
fprintf('%d issue(s)\n', numel(issues));
```

```text
2 issue(s)
```

The missing objective is reported as `invalid_id`, because a model without an objective cannot be written as FBC version 2 SBML. The other finding has the category `cross_reference`.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.utils import check_model

issues = check_model(model)
print(len(issues), "issue(s)")
for issue in issues[:5]:
    print(f"  {issue.category}: {issue.message}")
```

```text
1 issue(s)
  objective: No reaction has a nonzero objective coefficient.
```
:::
::::

:::{difference} MATLAB reports 2 issues and Python reports 1
Both report the missing objective. MATLAB also reports that one InChI string matches two metabolite names. In this file `F6P_c` has both the InChI and the formula of fructose 1,6-bisphosphate (`F16P_c`). The structural check finds the InChI, and [Comparison with a trusted model](#comparison-with-a-trusted-model) finds the formula.
:::

## Reaction balance

An unbalanced reaction can create matter. A reaction that creates ATP or a redox carrier can increase the predicted growth.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
balance = getElementalBalance(model);
fprintf('balanced %d, unbalanced %d, undecidable %d\n', ...
    sum(balance.balanceStatus == 1), ...
    sum(balance.balanceStatus == 0), ...
    sum(balance.balanceStatus < 0));
```

```text
balanced 28, unbalanced 24, undecidable 2
```

`getElementalBalance` returns a struct and prints nothing by default. `printUnbalanced` and `printUnparsable` add warnings for the two failure kinds separately, which separates a wrong reaction from an undecidable one.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.utils import get_elemental_balance

balances = get_elemental_balance(model)
counts = {"balanced": 0, "unbalanced": 0, "unknown": 0}
for balance in balances:
    counts[balance.status] += 1
print(counts)

for balance in balances:
    if balance.status == "unbalanced":
        print(f"  {balance.reaction_id}: {balance.imbalance}")
```

```text
{'balanced': 28, 'unbalanced': 24, 'unknown': 2}
  acOUT: {'C': -2.0, 'H': -4.0, 'O': -2.0}
  co2OUT: {'C': -1.0, 'O': -2.0}
  ethOUT: {'C': -2.0, 'H': -6.0, 'O': -1.0}
  glyOUT: {'C': -3.0, 'H': -8.0, 'O': -3.0}
  glcIN: {'C': 6.0, 'H': 12.0, 'O': 6.0}
  o2IN: {'O': 2.0}
  PGI: {'H': 1.0, 'O': 3.0, 'P': 1.0}
  PFK: {'C': 6.0, 'H': 13.0, 'O': 9.0, 'P': 1.0}
  FBP: {'C': 6.0, 'H': 17.0, 'O': 16.0, 'P': 3.0}
  ENO: {'H': -2.0, 'O': -1.0}
  PGL: {'H': 2.0, 'O': 1.0}
  TAL1: {'H': 1.0, 'O': 3.0, 'P': 1.0}
  TKI1TKI2b: {'H': 1.0, 'O': 3.0, 'P': 1.0}
  GPP: {'H': 2.0, 'O': 1.0}
  PDC: {'C': -1.0, 'O': -2.0}
  ADH1: {'C': 2.0, 'H': 6.0, 'O': 1.0}
  ALD6: {'H': 2.0, 'O': 1.0}
  ACS: {'H': 2.0, 'O': 1.0}
  PYC: {'H': 2.0, 'O': 1.0}
  CIT: {'H': 2.0, 'O': 1.0}
  FUM1: {'H': 2.0, 'O': 1.0}
  NADHX: {'H': -8.8, 'O': -4.4}
  FADHX: {'H': -8.799999999999994, 'O': -4.4}
  ATPX: {'H': 2.0, 'O': 1.0}
```
:::
::::

Six of the 24 unbalanced reactions are exchange reactions. They are unbalanced by design, because they are where mass enters and leaves, so the number is judged without them. Eleven more, such as `ENO` and `CIT`, have the same imbalance in `smallYeast`, because the model leaves out water. The other seven contain the errors of this file: a wrong coefficient in `PFK`, `FBP` and `ADH1`, a missing CO₂ in `PDC`, and the wrong formula of `F6P_c` in `PGI`, `TAL1` and `TKI1TKI2b`. The argument `rxns` (Python `reactions`) restricts the check to a subset.

## Reactions that cannot carry flux

A reaction that cannot carry flux under the current bounds is a gap, an error, or a reaction that waits for a medium that is not open. The test uses the bounds as they are and does not explore other media.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
canCarry = haveFlux(model);
fprintf('%d of %d reactions can carry flux\n', sum(canCarry), numel(model.rxns));
```

```text
2 of 54 reactions can carry flux
```

`haveFlux` counts a reaction as active when its flux exceeds `cutOff`, which is `1e-6` by default and keeps solver noise from counting as flux. It tests the reactions in shuffled order, and `seed` makes the order reproducible.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.flux_analysis import find_blocked_reactions

blocked = find_blocked_reactions(model)
print(f"{len(model.reactions) - len(blocked)} of {len(model.reactions)} "
      f"reactions can carry flux")
print("blocked:", sorted(blocked)[:5])
```

```text
2 of 54 reactions can carry flux
blocked: ['ACO', 'ACS', 'ADH1', 'ADH2', 'ALD6']
```
:::
::::

:::{difference} MATLAB returns the active reactions and Python returns the blocked reactions
`haveFlux` returns a logical vector that is true for each reaction that can carry flux. `find_blocked_reactions` returns the identifiers of the reactions that cannot carry flux. The two results are complementary: in the example, 2 reactions are active and 52 are blocked in both languages.
:::

`smallYeastBad` has glucose and oxygen uptake open. The same test on `smallYeast` with that medium finds 52 of 53 reactions active, and the 52 blocked reactions here are blocked by the errors that the other checks find. With the coefficient of `F16P_c` in `PFK` corrected, 53 of the 54 reactions carry flux, so one error can block most of the network. The two reactions that carry flux, `SDH` and `FRDS2`, are the reverse of each other and form a cycle ([Loops in flux ranges](fva.md#loops-in-flux-ranges)).

## Mass from nothing

A correct model with every uptake closed produces nothing. When it makes a metabolite, at least one reaction does not conserve mass. The balance check finds this reaction unless a formula is missing or wrong. This is the most damaging class of error, because such a model grows without a carbon source. The test does not find a loop that makes ATP from ADP and phosphate, because such a loop creates no mass. A `SHOULD FAIL` task that asks for ATP hydrolysis with nothing supplied finds it ([Metabolic tasks](tasks.md)).

The closed model has its sinks and demands closed together with its exchange reactions, because an open sink is an input. A model that is infeasible when closed, for instance because of a forced maintenance flux, cannot show a leak. The feasibility of the closed model should be checked before the leak test.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
exchangeRxns = getExchangeRxns(model);   % exchanges, sinks and demands
closed = setParam(model, 'eq', exchangeRxns, 0);
sol = solveLP(closed);
fprintf('closed model feasible: %d\n', ~isempty(sol.x));   % if not, it tests nothing

produced = canExchange(closed, 'produce');
fprintf('%d of %d metabolites producible from nothing\n', ...
    sum(produced), numel(produced));

[~, metabolite] = findLeakMetabolite(closed, 'produce');
fprintf('one leak: %s\n', strjoin(closed.mets(metabolite), ', '));
```

```text
closed model feasible: 1
33 of 52 metabolites producible from nothing
one leak: F6P_c
```

`getExchangeRxns` returns every reaction with metabolites on one side, which includes the sinks and demands. `canExchange` counts the leaks. `canExchange` and `findLeakMetabolite` take the direction as the second argument.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.gapfilling import find_leak_metabolite, gap_report

closed = model.copy()
for reaction in closed.boundary:      # exchanges, sinks and demands
    reaction.bounds = (0, 0)
closed.slim_optimize()
print("closed model:", closed.solver.status)   # if not optimal, it tests nothing

produced = gap_report(model).can_produce_without_input
print(f"{len(produced)} metabolite(s) producible from nothing: {sorted(produced)[:5]}")
print("one leak:", find_leak_metabolite(closed, "produce").metabolites)
```

```text
closed model: optimal
33 metabolite(s) producible from nothing: ['ACA_c', 'AC_c', 'AKG_m', 'BIOMASS_c', 'CI_m']
one leak: ['F6P_c', 'GP_c', 'PYR_c']
```

`gap_report` closes every boundary reaction, adds an output reaction for every metabolite, and lists in `can_produce_without_input` the metabolites whose output can carry flux.

`find_leak_metabolite` takes the direction as the second argument. The field `metabolites` of its result is a list, and more than one identifier means that the metabolites can be exchanged together. A manual closure closes `model.boundary`. `model.exchanges` omits sinks and demands, because cobrapy does not count them as exchanges.
:::
::::

:::{difference} MATLAB reports the leak `F6P_c` and Python reports three metabolites
`findLeakMetabolite` returns a single metabolite when one suffices, because it closes the output reactions of all other metabolites before the last solve. `find_leak_metabolite` closes only those of the other metabolites in its first solution, so its result can hold more metabolites.
:::

`findLeakMetabolite` (Python `find_leak_metabolite`) finds one leak with the smallest total flux, and `minNrFluxes` (Python `min_nr_fluxes`) minimises the number of reactions instead. The leak is a starting point. The function closes nothing, so it receives the closed copy. The direction `'consume'` finds a metabolite that disappears in the closed model.

`gapReport` (Python `gap_report`) closes the boundary reactions itself. When the model is infeasible with its own bounds or with the closed boundary, the function stops with an error that names the reactions with a forced flux. ATP maintenance should be set to zero before the call.

:::{admonition} Outlets for by-products in leak tests
:class: note

The leak-test functions assume that every metabolite can be excreted during the test. `canExchange` (Python `gap_report`) adds an output reaction for each metabolite that it checks, and `findLeakMetabolite` (Python `find_leak_metabolite`) takes `allowExcretion` (Python `allow_excretion`), which is true by default. A hand-written loop adds the outlets explicitly. Testing one demand reaction at a time without outlets for the by-products reports zero leaks in this model where 33 are present, because the stoichiometry of a leaking reaction blocks it.
:::

## Errors hidden by cofactors

A reaction that makes matter can stay unnoticed when it needs ATP, NADH or NADPH that the closed model cannot supply. Three temporary reactions supply and remove these cofactors without a cost, and a wrong reaction then carries flux. The example closes the uptake of glucose and oxygen and maximises the sum of all products, before and after the three reactions are added. The minimum of the total flux leaves the reactions that the production needs.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
products = {'acOUT', 'biomassOUT', 'co2OUT', 'ethOUT', 'glyOUT'};
starved = setParam(model, 'eq', {'glcIN', 'o2IN'}, 0);
starved = setParam(starved, 'obj', products, 1);
sol = solveLP(starved);
fprintf('products: %.0f\n', abs(sol.f));

free.rxns = {'FREE_ATP', 'FREE_NADH', 'FREE_NADPH'};
free.equations = {'ATP <=> ADP + phosphate', 'NAD(+) <=> NADH', 'NADP(+) <=> NADPH'};
starved = addRxns(starved, free, 'eqnType', 2, 'compartment', 'c');
sol = solveLP(starved, 1);
fprintf('products with free cofactors: %.0f\n', sol.f);
active = find(abs(sol.x) > 1e-6);
eqns = constructEquations(starved, starved.rxns(active));
for i = 1:numel(active)
    fprintf('  %s: %s\n', starved.rxns{active(i)}, eqns{i});
end
```

```text
products: 0
products with free cofactors: 1000
  ethOUT: ethanol[c] =>
  ADH1: acetaldehyde[c] + NADH[c] => 2 ethanol[c] + NAD(+)[c]
  ADH2: ethanol[c] + NADP(+)[c] => acetaldehyde[c] + NADPH[c]
  FREE_NADH: NAD(+)[c] <=> NADH[c]
  FREE_NADPH: NADP(+)[c] <=> NADPH[c]
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.flux_analysis import pfba
from raven_toolbox.manipulation import add_reactions_from_equations

products = ["acOUT", "biomassOUT", "co2OUT", "ethOUT", "glyOUT"]
starved = model.copy()
for reaction in ("glcIN", "o2IN"):
    starved.reactions.get_by_id(reaction).bounds = (0, 0)
starved.objective = {starved.reactions.get_by_id(r): 1 for r in products}
print(f"products: {abs(starved.slim_optimize()):.0f}")

add_reactions_from_equations(starved, [
    {"id": "FREE_ATP", "equation": "ATP <=> ADP + phosphate"},
    {"id": "FREE_NADH", "equation": "NAD(+) <=> NADH"},
    {"id": "FREE_NADPH", "equation": "NADP(+) <=> NADPH"},
], mets_by="name", compartment="c")
print(f"products with free cofactors: {starved.slim_optimize():.0f}")
fluxes = pfba(starved).fluxes
for id_ in fluxes[fluxes.abs() > 1e-6].index:
    print(f"  {id_}: {starved.reactions.get_by_id(id_).reaction}")
```

```text
products: 0
products with free cofactors: 1000
  ethOUT: ETH_c -->
  ADH1: ACA_c + NADH_c --> 2.0 ETH_c + NAD_c
  ADH2: ETH_c + NADP_c --> ACA_c + NADPH_c
  FREE_NADH: NAD_c <=> NADH_c
  FREE_NADPH: NADP_c <=> NADPH_c
```
:::
::::

The model makes ethanol from nothing. `ADH1` makes two ethanol from one acetaldehyde, and `ADH2` turns one of them into acetaldehyde again. `ADH1` needs NADH and `ADH2` makes NADPH, so the pair is inactive until the cofactors are free. The correct coefficient of ethanol in `ADH1` is 1. The same test on `smallYeast` gives no product.

The three reactions leave out water and protons, and they are removed after the test, because a model that keeps them has free energy.

## Duplicate reactions

A reaction that is in the model twice, often under identifiers from two databases, doubles the capacity of the step and splits its gene rule. `findDuplicateRxns` (Python `find_duplicate_reactions`) compares the stoichiometry of all reactions. Two reactions that are the reverse of each other count as duplicates by default, and `ignoreDirection` (Python `ignore_direction`) set to `false` leaves them out.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
pairs = findDuplicateRxns(good);
for i = 1:size(pairs, 1)
    fprintf('%s and %s\n', good.rxns{pairs(i, :)});
end
```

```text
ethOUT and ethIN
SDH and FRDS2
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import find_duplicate_reactions

for group in find_duplicate_reactions(good):
    print(" and ".join(rxn.id for rxn in group))
```

```text
ethOUT and ethIN
SDH and FRDS2
```
:::
::::

Both pairs in `smallYeast` are reverse reactions, and neither is an error: `ethOUT` and `ethIN` are the secretion and the uptake of ethanol, and `SDH` and `FRDS2` are different enzymes. Names, bounds and gene rules are not compared, so each pair is checked by hand. `contractModel` (Python `contract_model`) merges duplicates in the same direction ([Combining and simplifying models](combining.md)). It does not merge two irreversible reactions in opposite directions, such as these pairs.

## Form of the gene rules

A gene rule in the form of a list of alternative enzyme complexes, `(A and B) or C`, is read in the same way by every function. `findPotentialErrors` (Python `find_non_dnf_grrules`) lists the rules with an `or` inside an `and`. The rules of the example model are correct, so the example changes one in a copy.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
wrongRule = changeGrRules(good, {'PFK'}, {'YGR240C and (YMR205C or YBR196C)'});
issues = findPotentialErrors(wrongRule);
for i = 1:numel(issues)
    fprintf('%s: %s\n', issues(i).rxn, issues(i).grRule);
end
```

```text
PFK: YGR240C and (YMR205C or YBR196C)
```

Despite its name, `findPotentialErrors` checks only the gene rules. It also lists rules that cannot be parsed.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import change_gene_reaction_rules
from raven_toolbox.utils import find_non_dnf_grrules

wrong_rule = good.copy()
change_gene_reaction_rules(wrong_rule, {"PFK": "YGR240C and (YMR205C or YBR196C)"})
for issue in find_non_dnf_grrules(wrong_rule):
    print(f"{issue.reaction_id}: {issue.gpr}")
```

```text
PFK: YGR240C and (YMR205C or YBR196C)
```
:::
::::

Such a rule can be correct biology, for example a complex with one subunit that has two isoforms. [Normalising a gene rule](editing.md#normalising-a-gene-rule) shows how it is written as separate complexes.

## Comparison with a trusted model

When a check reports a finding, a comparison with the last version that passed shows whether the finding is new.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
report = diffModels(good, model);
fprintf('equal: %d, %d difference(s)\n', report.equal, numel(report.differences));
fprintf('only in the good model: %d reactions\n', numel(report.rxnsOnlyInA));
fprintf('only in this one:       %d reactions\n', numel(report.rxnsOnlyInB));
```

```text
equal: 0, 11 difference(s)
only in the good model: 1 reactions
only in this one:       2 reactions
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.comparison import diff_models

difference = diff_models(good, model)
print(difference)
```

```text
Models differ (11 differences):
  - reactions only in A (1): ['ethIN']
  - reactions only in B (2): ['ADH2', 'PDC_2']
  - ADH1: coef[ETH_c] A=1 B=2
  - ADH1: bounds A=(-1000.0, 1000.0) B=(0.0, 1000.0)
  - FBP: coef[F6P_c] A=1 B=2
  - PDC: stoichiometry has different mets
  - PFK: coef[F16P_c] A=1 B=2
  - biomassOUT: objective A=1.0 B=0.0
  - glcIN: bounds A=(0.0, 0.0) B=(0.0, 1000.0)
  - o2IN: bounds A=(0.0, 0.0) B=(0.0, 1000.0)
  - met F6P_c: formula A=C6H13O9P B=C6H14O12P2
```
:::
::::

`diffModels` (Python `diff_models`) compares two models entry by entry. It reports the reactions that are unique to each model and the shared reactions that differ in stoichiometry, bounds, objective coefficient, gene rule or metabolite properties. [Comparing models](comparing.md) uses the same function, and here it compares a model with its last good version.

:::{admonition} Troubleshooting
:class: warning

- A model is judged by whether it solves. An unbalanced reaction can improve the solve. Check the balance first, and trust the growth rate afterwards.
- Every unbalanced reaction is treated as an error. Exchange, demand, sink and biomass pseudoreactions are unbalanced by design.
- The result is undecidable (`-1` or `-2` in MATLAB, `unknown` in Python). A metabolite without a formula, or a formula that cannot be parsed, makes the balance undecidable. Add the formula and repeat the check.
:::

## See also

- [Editing an existing model](editing.md): fixing what the checks find.
- [Model structure and identifiers](model-structure.md): what the structural checks cover.
- [Growth media and conditions](media.md): closing the medium, as in [Mass from nothing](#mass-from-nothing).
