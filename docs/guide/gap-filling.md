# Gap-filling

A draft model has holes: reactions that cannot carry flux because an upstream step is missing, metabolites that nothing produces, or a biomass component that the network cannot make. Gap-filling adds reactions from a template until the holes close. Which holes are worth closing is a decision for the curator.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `gapReport` | `gap_report` | find the holes first |
| `fillGaps` | `connect_blocked_reactions` | add template reactions so that blocked reactions can carry flux |
| `gapFillFastLP` | `fill_gaps_fast_lp` | add template reactions so that blocked reactions can carry flux, with linear programming (LP, fastGapFill); more additions |
| `gapFillMILP` | `fill_gaps_milp` | add the fewest template reactions so that the model grows, with a mixed-integer linear program (MILP) |
| `gapFillTopological` | `analyse_topology` | connectivity without solving an LP |
| `fitTasks` | `fill_tasks` | fill until a task passes ([Metabolic tasks](tasks.md)) |

`gapFillTopological` (Python `analyse_topology`) needs no solver. Its seeds are the metabolites of the uptake reactions, and its targets are the metabolites of the objective reaction, unless both are given.

## Choice of function

| Question | Function | Reactions that it adds |
|---|---|---|
| What does the model need to grow? | `gapFillMILP` (Python `fill_gaps_milp`) | the smallest set; other blocked reactions stay blocked |
| What connects the blocked reactions? | `fillGaps` (Python `connect_blocked_reactions`) | few, and a small number of blocked reactions can stay blocked |
| What connects as many blocked reactions as possible? | `gapFillFastLP` (Python `fill_gaps_fast_lp`) | two to three times as many as were missing in the comparison |
| What does the model need to perform a task? | `fitTasks` (Python `fill_tasks`) | the reactions that each task needs; not part of the comparison |

The functions were compared on eight curated models from which reactions had been removed ([Comparison of gap-filling methods](../parameter-tuning/studies/gap-filling-methods.md)). On the medium of the model, more than 90 % of the reactions that `gapFillMILP` (Python `fill_gaps_milp`) added were removed ones. The value was 57 to 58 % for `fillGaps` (Python `connect_blocked_reactions`) and 33 to 34 % for `gapFillFastLP` (Python `fill_gaps_fast_lp`). Each added reaction needs a review, so a function that adds more reactions needs more curation.

## Setup

A gap-filling example needs a draft with holes and a template to fill them from. `smallYeast.yml` is both: its medium is opened, a copy is taken and one reaction is removed from the copy. Gap-filling should add back the reaction that was removed, which can be checked directly.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
template = readYAMLmodel('smallYeast.yml');
template = setParam(template, 'ub', {'glcIN', 'o2IN'}, [1 1000]);

draft = removeReactions(template, {'ADH1'});   % alcohol dehydrogenase
draft.id = 'draft';   % fillGaps refuses a template sharing the model's id
fprintf('draft %d rxns, template %d rxns\n', numel(draft.rxns), numel(template.rxns));
```

```text
draft 52 rxns, template 53 rxns
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import cobra
from raven_toolbox.io import read_yaml_model

cobra.Configuration().processes = 1     # FVA below spawns workers otherwise

template = read_yaml_model("smallYeast.yml")
template.reactions.get_by_id("glcIN").upper_bound = 1.0
template.reactions.get_by_id("o2IN").upper_bound = 1000.0

draft = template.copy()
draft.remove_reactions([draft.reactions.get_by_id("ADH1")])   # alcohol dehydrogenase
print(f"draft {len(draft.reactions)} rxns, template {len(template.reactions)} rxns")
```

```text
draft 52 rxns, template 53 rxns
```
:::
::::

With the medium as given in the model (closed), 51 of the 53 reactions of `smallYeast` are blocked, because nothing can enter. Gap-filling a model in that state asks the wrong question.

## Finding holes

A model that is gap-filled without a check of its holes acquires reactions that nobody can justify. The check starts from the reactions that cannot carry flux.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
canCarry = haveFlux(draft);
fprintf('%d of %d reactions can carry flux\n', sum(canCarry), numel(draft.rxns));
```

```text
50 of 52 reactions can carry flux
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.flux_analysis import find_blocked_reactions

blocked = find_blocked_reactions(draft)
print(f"{len(blocked)} of {len(draft.reactions)} reactions are blocked")
print(sorted(blocked)[:5])
```

```text
2 of 52 reactions are blocked
['ethIN', 'ethOUT']
```
:::
::::

## Connectivity gap-filling

Connectivity gap-filling is structural. It finds the template reactions that let a blocked reaction carry flux. It does not consider growth.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
% fillGaps solves a MILP: GLPK warns and solves it, setRavenSolver('gurobi') is faster
[newConnected, cannotConnect, addedRxns] = fillGaps(draft, {template}, ...
    'allowNetProduction', true, 'useModelConstraints', false);
fprintf('%d added: %s\n', numel(addedRxns), strjoin(addedRxns, ', '));
```

```text
[Warning: Solving a MILP with GLPK. This works for small problems, but for larger problems Gurobi is much faster and more reliable; select it with setRavenSolver('gurobi'). Silence this warning with warning('off','RAVEN:glpkMILP').]
1 added: ADH1
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.gapfilling import connect_blocked_reactions

result = connect_blocked_reactions(draft, template, allow_net_production=True)
print(f"{len(result.added_reactions)} added: "
      f"{', '.join(sorted(result.added_reactions))}")
```

```text
1 added: ADH1
```
:::
::::

Both toolboxes return the reaction that was removed, and this identity is the result to report. `fillGaps` (Python `connect_blocked_reactions`) solves a MILP. It also returns the newly connected reactions and the reactions that it does not connect. For these two lists, a reaction counts as blocked when it cannot carry flux whatever the size of the bounds, so the glucose uptake of 1 in this example does not matter. Here, `ethOUT` is newly connected and `ethIN` is not connected, which are the two reactions that the check of the holes finds. A bound of 0 stays 0, so the uptake reactions of the medium have to be open ([Comparison of gap-filling methods](../parameter-tuning/studies/gap-filling-methods.md)).

`allowNetProduction` (Python `allow_net_production`) sets how strict the test is. A reaction can be blocked because a substrate is unavailable or because a product has nowhere to go. With net production allowed, the first case counts. Turning it off asks the harder question and usually adds more reactions.

## LP formulation

In MATLAB, `fillGaps` takes a cell array of templates, and `gapFillFastLP` and `gapFillMILP` take one model.

`gapFillFastLP` (Python `fill_gaps_fast_lp`) (fastGapFill) solves at most one LP per blocked reaction. Each LP forces a flux through that reaction and minimises the sum of the absolute fluxes of all other reactions of the merged model. The set over all LPs can be larger than the smallest set of template reactions. The method is fast and scales to a genome-scale draft.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[addedRxns, outModel] = gapFillFastLP(draft, template);   % LP, GLPK is enough
fprintf('%d reactions added\n', numel(addedRxns));
```

```text
gapFillFastLP: 2 blocked reaction(s) found in draft model.
[Warning: ... were renamed: ...]

gapFillFastLP: 1 reaction(s) cannot be rescued by the universal database.
gapFillFastLP: 1/2 blocked reaction(s) are rescuable.
gapFillFastLP: added 5 reaction(s) from universal database.
5 reactions added
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.gapfilling import fill_gaps_fast_lp

result = fill_gaps_fast_lp(draft, template, verbose=False)
print(f"{len(result.added_reactions)} reactions added")
```

```text
2 reactions added
```
:::
::::

`gapFillFastLP` (Python `fill_gaps_fast_lp`) merges the whole template into the draft and renames every identifier that the draft already has. The MATLAB function lists the renamed identifiers in a warning. The merged model therefore holds a second copy of the reactions of the draft, with the suffix `_smallYeast` here. A flux through a reaction and through its copy have the same cost, so the LP has alternative optima and the solver selects one. `ADH1` is in every result, and an added reaction with the suffix is a copy of a reaction that the draft already has.

:::{difference} The number of added reactions depends on the toolbox and the solver
With another solver, this example adds more copies of draft reactions. `ADH1` is in every result.
:::

## MILP formulation

The MILP formulation answers another question: which template reactions does the model need to grow. It adds the smallest set and does not connect other blocked reactions ([Comparison of gap-filling methods](../parameter-tuning/studies/gap-filling-methods.md)). At this size GLPK solves it in both toolboxes. On a genome-scale model it is much slower, and Gurobi is preferable.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[addedRxns, outModel] = gapFillMILP(draft, template);
fprintf('%d reactions added\n', numel(addedRxns));
```

```text
[Warning: ... were renamed: ...]

gapFillMILP: merged model has 52 mets, 105 rxns (52 draft, 52 universal).
gapFillMILP: 52 database candidates.
gapFillMILP: setting minGrowth = 0.02443 (10% of max 0.2443).
gapFillMILP: solving MILP (157 vars, 52 binary, 157 constraints)...
[Warning: Solving a MILP with GLPK. This works for small problems, but for larger problems Gurobi is much faster and more reliable; select it with setRavenSolver('gurobi'). Silence this warning with warning('off','RAVEN:glpkMILP').]
gapFillMILP: added 0 universal reaction(s).
0 reactions added
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.gapfilling import fill_gaps_milp

result = fill_gaps_milp(draft, template)
print(f"{len(result.added_reactions)} reactions added")
```

```text
fill_gaps_milp: merged model has 105 reactions (52 draft, 53 template).
fill_gaps_milp: setting min_growth = 0.02443 (10% of FBA max 0.2443).
fill_gaps_milp: solving MILP (53 database candidates)...
fill_gaps_milp: added 0 template reaction(s).
0 reactions added
```
:::
::::

Zero is the correct result here. Without `ADH1` the draft grows at 0.1222 /h, which meets the default lower limit of 10 % of the maximum of the merged model (0.02443 /h in both tools). The template repeats the reactions of the draft, including its uptake reactions, so the merged model can take up twice the glucose and its maximum is 0.2443 /h. The MILP has nothing to add. A repair appears when a reaction that growth needs is removed, such as hexokinase:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
draft2 = removeReactions(template, {'HXK'});   % hexokinase
draft2.id = 'draft2';
sol = solveLP(draft2);
fprintf('draft growth %.4f\n', sol.f);
[addedRxns, filled] = gapFillMILP(draft2, template);
fprintf('added: %s\n', strjoin(addedRxns, ', '));
sol = solveLP(filled);
fprintf('filled growth %.4f\n', sol.f);
```

```text
draft growth 0.0000
[Warning: ... were renamed: ...]

gapFillMILP: merged model has 52 mets, 105 rxns (52 draft, 52 universal).
gapFillMILP: 52 database candidates.
gapFillMILP: setting minGrowth = 0.02443 (10% of max 0.2443).
gapFillMILP: solving MILP (157 vars, 52 binary, 157 constraints)...
[Warning: Solving a MILP with GLPK. This works for small problems, but for larger problems Gurobi is much faster and more reliable; select it with setRavenSolver('gurobi'). Silence this warning with warning('off','RAVEN:glpkMILP').]
gapFillMILP: added 1 universal reaction(s).
added: HXK
filled growth 0.1222
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
draft2 = template.copy()
draft2.remove_reactions([draft2.reactions.get_by_id("HXK")])   # hexokinase
print(f"draft growth {draft2.slim_optimize():.4f}")
result = fill_gaps_milp(draft2, template, verbose=False)
print(f"added: {result.added_reactions}")
print(f"filled growth {result.model.slim_optimize():.4f}")
```

```text
draft growth 0.0000
added: ['HXK']
filled growth 0.1222
```
:::
::::

Hexokinase is added back, and the model grows. The growth of the filled model is calculated after every filling, because a filled model does not always grow. The solver accepts a small flux through a reaction that it does not select, and this flux can cover the demand for a trace component of the biomass.

:::{difference} Python tests the growth of the filled model and MATLAB does not
`fill_gaps_milp` returns the status `not_restored` when the filled model does not grow. `gapFillMILP` has no such test. In the comparison, 84 % of the models filled in MATLAB and 66 % of those filled in Python grew on their own medium.
:::

`gapFillMILP` (Python `fill_gaps_milp`) adds template reactions, and the reactions of the draft keep their bounds, including forced fluxes such as the ATP maintenance. A draft reaction that runs in the wrong direction is therefore not reversed to close a gap. It is a curation finding: the bounds are corrected in the draft ([Editing an existing model](editing.md)) and the filling is repeated.

## Filling towards a task

Connectivity gap-filling asks whether a reaction can carry flux. The question whether the model can perform a function, such as growing or producing a compound, is answered by filling against a task list. The example uses `draft2`, which lacks hexokinase.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
tasks = parseTaskList('tasks.txt');
[outModel, addedRxns] = fitTasks(draft2, template, [], 'taskStructure', tasks);
fprintf('added: %s\n', strjoin(template.rxns(any(addedRxns, 2)), ', '));
```

```text
[Warning: Exchange metabolites should normally not be removed from the model when using checkTasks. Inputs and outputs are defined in the task file instead. Use importModel(file,false) to import a model with exchange metabolites remaining]
[Warning: Solving a MILP with GLPK. This works for small problems, but for larger problems Gurobi is much faster and more reliable; select it with setRavenSolver('gurobi'). Silence this warning with warning('off','RAVEN:glpkMILP').]
[GROWTH] Growth on glucose: Added 1 reaction(s), 1 reactions added in total
[Warning: "[LEAK] Biomass from nothing" is set as SHOULD FAIL. Such tasks cannot be modelled using this approach and the task is therefore ignored]
added: HXK
```

`rxnScores` accepts negative scores and maximises their sum, so a reaction with a score closer to zero is cheaper to add. `gapFillMode` selects the back-end: `'merge'` combines the reference model with the draft for every task, and `'preMerged'` expects a reference that already contains the draft, which is the form that ftINIT passes.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.init import fill_tasks
from raven_toolbox.tasks import parse_task_list

tasks = parse_task_list("tasks.txt")
result = fill_tasks(draft2, template, tasks)
print(f"added: {result.added_reactions}, failed: {result.failed_tasks}")
```

```text
added: ['HXK'], failed: []
```

A task with `SHOULD FAIL` is ignored.
:::
::::

:::{difference} MATLAB leaves the exchange reactions open and Python closes them
In MATLAB, `fitTasks` keeps the exchange reactions of the draft open, and a task can pass because of an uptake that it does not list. In Python, `fill_tasks` closes every boundary reaction during the test and the filling, so the inputs and outputs of the task are the whole boundary. The same draft and task list can therefore give different additions.
:::

[Metabolic tasks](tasks.md) describes the task list, and [Context-specific models](init.md) describes the repair of a model that ftINIT has reduced, which is the role of `fitTasks` (Python `fill_tasks`).

`fitTasks` (Python `fill_tasks`) fills one task at a time, so the order of the task list can change the result. `rxnScores` (Python `rxn_scores`) weights the candidates. ftINIT uses this to prefer reactions that its expression data support.

:::{admonition} Troubleshooting
:class: warning

- The identifiers do not line up. Gap-filling adds what it can match. Two models built from different databases share almost no metabolite identifiers, and gap-filling then adds nothing or adds duplicates.
- Every gap is filled. Some reactions are blocked because the organism cannot perform them. Each addition is a claim about biology, and one call can add many.
- Net production hides the problem. `allowNetProduction` (Python `allow_net_production`) makes more reactions look connectable because it ignores where the products go. It helps in early stages and misleads in later stages.
- A MILP runs on a genome-scale model. It is slow, most of all on GLPK, so set a time limit ([Solvers and configuration](solvers.md)).
- A draft reaction runs in the wrong direction. `gapFillMILP` (Python `fill_gaps_milp`) does not change the reactions of the draft, so the wrong direction appears as a failed fill or as a detour around the reaction.
- The numbers of added reactions of the two toolboxes are compared. The toolboxes treat different reactions as candidates, so the counts are comparable only when the draft has none of the reactions of the template.
:::

## See also

- [Quality control](quality-control.md): finding the holes and deciding which matter.
- [Metabolic tasks](tasks.md): the other way to state what the model must do.
- [Reading and writing models](io.md): saving the filled model with a record of what was added.
