# Editing an existing model

Curation consists mostly of edits: a wrong stoichiometry, a superseded gene association or a reaction that does not belong in the model. Both toolboxes have functions for these edits.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `changeRxns` | `change_reaction_equations` | replace the stoichiometry of a reaction |
| `changeGrRules` | `change_gene_reaction_rules` | set or extend gene associations |
| `standardizeGrRules` | none | write the gene rules in one form |
| `grRuleToDNF` | `gpr_to_dnf` | list the alternative complexes of a gene rule |
| `renameModelGenes` | `rename_model_genes` | replace gene identifiers with a table |
| `replaceMets` | `replace_metabolite` | merge one metabolite into another |
| `setParam` | `Reaction.bounds` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>`, `set_variance_bounds` | change bounds and objective |
| `removeReactions` | `Model.remove_reactions` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | delete reactions |
| `removeMets` | `remove_metabolites` | delete metabolites |
| `removeGenes`, `deleteUnusedGenes` | `remove_genes` | delete genes |

## Setup

The model is `smallYeast.yml` from [`docs/data/`](../data/README.md).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('smallYeast.yml');
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model

model = read_yaml_model("smallYeast.yml")
```
:::
::::

## Fixing a stoichiometry

The whole equation is given. The toolbox rewrites the column of the reaction in the stoichiometric matrix, which keeps all fields consistent.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = changeRxns(model, {'PGI'}, {'G6P_c <=> F6P_c'});
idx = getIndexes(model, 'PGI', 'rxns');
eqn = constructEquations(model, model.rxns(idx));
fprintf('%s\n', eqn{1});
```

```text
alpha-D-glucose 6-phosphate[c] <=> beta-D-fructofuranose 6-phosphate[c]
```

`changeRxns` takes two matching lists of reactions and equations. It has the options `eqnType`, `compartment` and `allowNewMets` of `addRxns`.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import change_reaction_equations

change_reaction_equations(model, {"PGI": "G6P_c <=> F6P_c"})
print(model.reactions.get_by_id("PGI").reaction)
```

```text
G6P_c <=> F6P_c
```

`change_reaction_equations` takes a mapping from reaction to equation. It has the options `mets_by`, `compartment`, `allow_new_mets` and `new_met_prefix` of `add_reactions_from_equations`.
:::
::::

A batch of curated reactions, which is what a curation spreadsheet turns into, is applied in one call. Every identifier must exist in the model, because `changeRxns` (Python `change_reaction_equations`) changes reactions and does not add them. Metabolites are matched by identifier by default. An unknown metabolite in an equation raises an error unless `allowNewMets` (Python `allow_new_mets`) is set.

The bounds are not changed. Rewriting an equation from `=>` to `<=>` does not make the reaction reversible, because the bounds (`lb` and `ub` in MATLAB) set the direction and the arrow does not. [Changing bounds and the objective](#changing-bounds-and-the-objective) sets them separately.

## Changing a gene association

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = changeGrRules(model, {'PGI'}, {'YBR196C or YLR354C'});
disp(model.grRules{idx});
```

```text
YBR196C or YLR354C
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import change_gene_reaction_rules

change_gene_reaction_rules(model, {"PGI": "YBR196C or YLR354C"})
pgi = model.reactions.get_by_id("PGI")
print(pgi.gene_reaction_rule)
print("genes now:", sorted(gene.id for gene in pgi.genes))
```

```text
YBR196C or YLR354C
genes now: ['YBR196C', 'YLR354C']
```
:::
::::

A gene that is not in the model is created. `replace=false` (Python `replace=False`) appends an isozyme to the rule and gives `(old) or (new)`, which records an additional catalyst. The default overwrites the rule. A reaction without a rule receives the new rule alone, without empty brackets.

## Renaming genes

A table with the old and the new identifiers renames genes in the whole model, for example from locus tags to gene names or to the identifiers of a new genome annotation. The table can also be the path of a tab-delimited file with a header line.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
geneTable = table({'YBR196C'; 'YLR354C'}, {'PGI1'; 'TAL1'}, ...
    'VariableNames', {'locus', 'name'});
[~, renamed] = evalc('renameModelGenes(model, geneTable, ''locus'', ''name'')');
disp(renamed.grRules{idx});
```

```text
PGI1 or TAL1
```

`evalc` keeps the progress messages and the list of unchanged genes out of the example.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import pandas as pd

from raven_toolbox.curation import rename_model_genes

gene_table = pd.DataFrame({"locus": ["YBR196C", "YLR354C"], "name": ["PGI1", "TAL1"]})
renamed = model.copy()
result = rename_model_genes(renamed, gene_table, "locus", "name")
print(renamed.reactions.get_by_id("PGI").gene_reaction_rule)
print(result.renamed, "renamed,", len(result.unmapped), "unchanged")
```

```text
PGI1 or TAL1
2 renamed, 59 unchanged
```

`result.unmapped` lists the unchanged genes. The function changes the model itself, so the example renames a copy.
:::
::::

A gene without an entry in the table keeps its identifier. Two genes that get the same new identifier become one gene.

## Merging two metabolites

One compound can be in a model under two names, usually after two models or databases are combined. The reactions of the two entries are then not connected. The example adds such an entry for glucose 6-phosphate, with a second phosphoglucose isomerase, and merges it into the existing metabolite.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
extra.mets = {'G6P_2'};
extra.metNames = {'glucose-6-P'};
extra.compartments = 'c';
twice = addMets(model, extra);
second.rxns = {'PGI_2'};
second.equations = {'G6P_2 <=> F6P_c'};
twice = addRxns(twice, second, 'eqnType', 1);

[merged, removedRxns] = replaceMets(twice, 'G6P_2', 'G6P_c', 'identifiers', true);
fprintf('%d -> %d metabolites\n', numel(twice.mets), numel(merged.mets));
fprintf('removed: %s\n', strjoin(cellstr(removedRxns), ', '));
```

```text
53 -> 52 metabolites
removed: PGI_2
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra import Metabolite

from raven_toolbox.manipulation import add_reactions_from_equations, replace_metabolite

merged = model.copy()
merged.add_metabolites([Metabolite("G6P_2", name="glucose-6-P", compartment="c")])
add_reactions_from_equations(merged, [{"id": "PGI_2", "equation": "G6P_2 <=> F6P_c"}])
before = len(merged.metabolites)

removed = replace_metabolite(merged, "G6P_2", "G6P_c", identifiers=True)
print(f"{before} -> {len(merged.metabolites)} metabolites")
print("removed:", ", ".join(removed))
```

```text
53 -> 52 metabolites
removed: PGI_2
```
:::
::::

The two isomerases are the same reaction after the merge, so one of them is removed. Duplicates that differ in reversibility both stay. With identifiers, as in the example, one metabolite is merged into the other, which keeps its name and annotation. By default the two arguments are names. Every metabolite with the old name then gets the name and annotation of the replacement, and all metabolites that share this name and a compartment are merged.

## Normalising a gene rule

Rules that mix `and` and `or` in nested brackets are difficult to compare and to score. Disjunctive normal form is a flat `or` of `and` groups, one group per alternative complex. `grRuleToDNF` (Python `gpr_to_dnf`) converts one rule to this form and returns the complexes as lists. In MATLAB, `standardizeGrRules` writes the rules of a whole model with the same brackets and operators, and reports the rules that are not in disjunctive normal form without converting them.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
grRules = standardizeGrRules(model);
fprintf('%s\n', grRules{idx});
```

```text
YBR196C or YLR354C
```

`standardizeGrRules` returns the rules and a matching `rxnGeneMat` and no model, so they take effect when they are assigned to `model.grRules` and `model.rxnGeneMat`. Disjunctive normal form is the form that the scoring in [Context-specific models](init.md) expects.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.core.gene import GPR

from raven_toolbox.manipulation import gpr_to_dnf
from raven_toolbox.utils import is_dnf

rule = "YBR196C and (YLR354C or YGR192C)"
print("already DNF:", is_dnf(rule))
print(gpr_to_dnf(GPR.from_string(rule)))
```

```text
already DNF: False
[['YBR196C', 'YLR354C'], ['YBR196C', 'YGR192C']]
```

`is_dnf` takes a rule string, and `gpr_to_dnf` takes a rule string or the parsed `GPR` object of cobrapy.
:::
::::

## Changing bounds and the objective

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = setParam(model, 'lb', 'PGI', 0);        % make it irreversible
model = setParam(model, 'obj', 'biomassOUT', 1);
fprintf('bounds: [%g %g]\n', model.lb(idx), model.ub(idx));
```

```text
bounds: [0 1000]
```

`setParam` takes `'lb'`, `'ub'`, `'eq'`, `'obj'`, `'rev'`, `'var'` and `'unc'`. It applies a list of values to a list of reactions, or one value to all, in a single call. `'var'` sets the bounds around a measured value, and its last argument is the total width in per cent, so 5 gives 97.5 % to 102.5 % of the value.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
model.reactions.get_by_id("PGI").bounds = (0, 1000)
model.objective = "biomassOUT"
print("bounds:", model.reactions.get_by_id("PGI").bounds)
```

```text
bounds: (0, 1000)
```

`set_variance_bounds(model, reactions, values, percent)` of raven-toolbox sets the bounds around measured values. `percent` is the total width, so 5 gives 97.5 % to 102.5 % of the value.
:::
::::

## Deleting metabolites, reactions and genes

A deletion can leave metabolites and genes that no reaction uses.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
before = numel(model.rxns);
reduced = removeReactions(model, {'ACO'}, ...
    'removeUnusedMets', true, 'removeUnusedGenes', true);
fprintf('%d -> %d reactions, %d -> %d genes\n', before, numel(reduced.rxns), ...
    numel(model.genes), numel(reduced.genes));
```

```text
53 -> 52 reactions, 61 -> 60 genes
```

`removeUnusedMets` and `removeUnusedGenes` remove the unused metabolites and genes, and both default to `false`. `removeUnusedComps` does the same for compartments when `removeUnusedMets` is true, and `deleteUnusedGenes` performs the gene part alone.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
before = len(model.reactions), len(model.genes)

with model:
    model.remove_reactions([model.reactions.get_by_id("ACO")], remove_orphans=True)
    print(f"{before[0]} -> {len(model.reactions)} reactions, "
          f"{before[1]} -> {len(model.genes)} genes")
```

```text
53 -> 52 reactions, 61 -> 60 genes
```

`remove_orphans=True` removes the unused metabolites and genes, and the default is `False`. A deletion inside `with model:` is undone when the block ends, so the effect of a deletion can be measured without keeping it.
:::
::::

By default, `removeReactions` (Python `remove_reactions`) leaves metabolites and genes that nothing refers to, and they appear later as gaps.

## Deleting a gene

Deleting a gene differs from deleting its reactions. The gene and its occurrences in the reaction rules are removed, and the reactions stay with rewritten rules. With the default policy for a reaction that has no catalyst left, the flux state equals that of a knockout (bounds `(0, 0)`), and the model differs because the gene is gone.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
reduced = removeGenes(model, {'YBR196C'});
fprintf('%d -> %d genes\n', numel(model.genes), numel(reduced.genes));
disp(reduced.grRules{getIndexes(reduced, 'PGI', 'rxns')});
```

```text
61 -> 60 genes
YLR354C
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import remove_genes

with model:
    remove_genes(model, ["YBR196C"])
    print(len(model.genes), "genes")
    print("PGI rule:", repr(model.reactions.get_by_id("PGI").gene_reaction_rule))
```

```text
60 genes
PGI rule: 'YLR354C'
```
:::
::::

`removeGenes` (Python `remove_genes`) rewrites each affected rule without the removed gene. A reaction that has no catalyst left stays in the model with its rule dropped and its bounds set to `(0, 0)`. This is the default, `removeBlockedRxns=false` (Python `blocked_reactions="constrain"`), and in Python it is the bound state that `knock_out_model_genes` leaves. In Python, `blocked_reactions="keep"` keeps the bounds of the blocked reactions. `removeBlockedRxns=true` (Python `blocked_reactions="remove"`) deletes them, which turns a gene deletion into a reaction deletion. [Deletions and essentiality](deletions.md) covers when that is the question.

When at least one requested gene is in the model, the genes that no remaining reaction used before the removal are removed as well, including genes that were not requested. When no requested gene is in the model, no gene is removed. In MATLAB, `standardizeRules` is on by default and normalises the rewritten rules.

:::{admonition} Troubleshooting
:class: warning

- `model.S` is edited by hand in MATLAB. Adding or removing a row or column of `model.S` leaves the other fields with the wrong length. `changeRxns` edits a reaction consistently.
- A deleted reaction leaves metabolites without a reaction. Without the orphan flags, metabolites that nothing produces or consumes remain in the model and appear as gaps ([Quality control](quality-control.md)).
- A gene rule that was meant to be extended is overwritten. `changeGrRules` (Python `change_gene_reaction_rules`) replaces the rule by default.
- Python edits the model in place. MATLAB copies the struct on assignment, so `modelB = removeReactions(modelA, ...)` leaves `modelA` unchanged. In Python, `model.copy()` or `with model:` keeps the original.
:::

## See also

- [Building a model from scratch](building.md): the same operations in the other direction.
- [Model structure and identifiers](model-structure.md): the reason RAVEN needs dedicated deletion functions.
- [Quality control](quality-control.md): checking the result of an edit.
