# Table-driven curation

Curation by single function calls is hard to review and to repeat. Both toolboxes accept curation as tables, with one row per metabolite, gene or reaction, in tab-separated files that a spreadsheet edits and a pull request shows as a difference.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `curateModelFromTables` | `batch_curate_from_tsv` | apply curation tables from files |
| `curateModelFromTables` | `batch_curate` | apply curation tables from DataFrames in memory |

## The tables

There are four tables. Each is optional, except that the two reaction tables are used together.

| Table | Required columns | Optional columns |
|---|---|---|
| metabolites | `metNames`, `comps` | `formula`, `charge`, `inchi`, `metNotes`, then one column per MIRIAM namespace |
| genes | `genes` | `geneShortNames`, then MIRIAM |
| reactions | `rxnIdx`, `rxnNames` | `grRules`, `lb`, `ub`, `rev`, `subSystems`, `eccodes`, `rxnNotes`, `rxnReferences`, `rxnConfidenceScores`, then MIRIAM |
| reaction coefficients, one row per reaction and metabolite | `rxnIdx`, `rxnNames`, `metNames`, `comps`, `coefficient` | none |

Columns are found by their header, so the order does not matter and the optional columns can be omitted. Both toolboxes read a `grRules` cell with the grammar of `parseGrRule` (Python `parse_gr_rule`), so `G1&G2` is one gene identifier and `G1 & G2` is two genes joined by `and`. Metabolites are matched by `metaboliteName[comp]`, genes by their identifier in the column `genes`, and reactions by the stoichiometry of their reactants and products. A row that matches nothing adds a new entity, and a row that matches an existing entity overwrites it. `rxnIdx` links the two reaction tables and is local to the files, without meaning in the model. A reaction has the same `rxnIdx` and the same `rxnNames` in both tables.

## Setup

The files are `smallYeast.yml` and four tables from [`docs/data/`](../data/README.md): [`curation-mets.tsv`](../data/curation-mets.tsv), and for [Adding a reaction](#adding-a-reaction) [`curation-genes.tsv`](../data/curation-genes.tsv), [`curation-rxns.tsv`](../data/curation-rxns.tsv) and [`curation-rxns-coeffs.tsv`](../data/curation-rxns-coeffs.tsv). The model has formulas and no charges, which leaves the charge balance undecidable in [Getting started](getting-started.md). The table supplies four charges, together with formulas of the charged species, because a formula and a charge must describe the same species for the charge balance to work. The other metabolites of `smallYeast` keep their neutral formulas, so five reactions that were balanced become unbalanced: `PGK`, `IDP1`, `KGD1KGD2`, `MDH1` and `MAE1`. [Quality control](quality-control.md) finds them. They balance again after the other metabolites of these reactions are curated in the same way, except `MDH1`, which also needs a proton that this model does not contain.

```text title="curation-mets.tsv"
metNames	comps	formula	charge	metNotes
(S)-malate	m	C4H4O5	-2	charge assigned at pH 7.3
2-oxoglutarate	m	C5H4O5	-2	charge assigned at pH 7.3
2-phospho-D-glycerate	c	C3H4O7P	-3	charge assigned at pH 7.3
3-phospho-D-glycerate	c	C3H4O7P	-3	charge assigned at pH 7.3
```

## Applying a table

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('smallYeast.yml');
fprintf('charges before: %d\n', isfield(model, 'metCharges'));

curated = curateModelFromTables(model, 'curation-mets.tsv');
idx = getIndexes(curated, 'MAL_m', 'mets');
fprintf('%s charge %d, note: %s\n', curated.metNames{idx}, ...
    curated.metCharges(idx), curated.metNotes{idx});
```

```text
charges before: 0
[Warning: The following metabolites are already present in the model, their annotation will be overwritten to match the metsInfo file. If you do not particularly want to curate their annotations, it would be better to remove these metabolites from metsInfo: (S)-malate[m]
		2-oxoglutarate[m]
		2-phospho-D-glycerate[c]
		3-phospho-D-glycerate[c]]
(S)-malate charge -2, note: charge assigned at pH 7.3
```

The function creates `metCharges`, because the table supplies it, and sets it to `NaN` for the metabolites that the table does not name.

`curateModelFromTables` returns a new struct and leaves its input unchanged.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.curation import batch_curate_from_tsv
from raven_toolbox.io import read_yaml_model

model = read_yaml_model("smallYeast.yml")
print("charges before:", sum(1 for m in model.metabolites if m.charge is not None))

result = batch_curate_from_tsv(model, mets_tsv="curation-mets.tsv")
print("charges after: ", sum(1 for m in model.metabolites if m.charge is not None))
print("updated:", result.updated_metabolites)

mal = model.metabolites.get_by_id("MAL_m")
print(f"{mal.name} charge {mal.charge}, note: {mal.notes['note']}")
```

```text
charges before: 0
charges after:  4
updated: ['MAL_m', 'AKG_m', 'P2G_c', 'P3G_c']
(S)-malate charge -2, note: charge assigned at pH 7.3
```

`batch_curate_from_tsv` edits the model in place and returns a `CurationResult` that lists the added and the updated entities per entity type.

`batch_curate` takes the same four tables as DataFrames, for a pipeline that builds the tables and does not read them from disk.
:::
::::

## Adding entities and overwriting values

A row that matches nothing in the model adds a new entity. The identifiers of new metabolites and reactions are generated. Both toolboxes find the largest zero-padded number that has the prefix and continue from it, so the new identifiers continue the scheme of the model.

The prefixes are the arguments `metPrefix` (Python `met_id_prefix`) and `rxnPrefix` (Python `rxn_id_prefix`). The defaults are `M_` and `R_`, which give `M_0001` and `R_0001` in a model without such identifiers. A model derived from yeast-GEM uses `s_` and `r_`, and other prefixes give a model with two identifier schemes.

Adding a reaction needs both reaction tables. The row in the reactions table holds the bounds, the gene rule and the annotation. A new reaction needs a value for `lb`, which is 0 for an irreversible reaction. Without this value the lower bound becomes `-Inf` and the reaction is reversible, whatever the column `rev` contains. Without a value for `ub`, the upper bound is the default that the model stores (`model.annotation.defaultUB` in MATLAB), or `Inf` when it stores none. The rows in the coefficients table hold the stoichiometry, one row per metabolite, negative for substrates and positive for products, linked by `rxnIdx`. The metabolites named there, and the genes in the rule of a new reaction, must be in the model or in the tables of the same call. Otherwise the function raises `RAVEN:badInput` (Python `ValueError`) and does not change the model.

:::{admonition} Blank cells
:class: warning

An empty cell is an instruction. By default, it overwrites the existing value of the model, so a table written to correct one charge erases the text annotations in every column that is present and blank in that row. `overwriteWithEmpty=false` (Python `overwrite_with_empty=False`) keeps the existing values.

Some cells never overwrite: an empty `grRules` cell, and empty bounds. An empty charge or confidence score becomes 0 when another row has a value. A charge, confidence-score or annotation (MIRIAM) column without any value is not written. A text column that is present and blank in every row also clears the stored values.

Leave out the columns that are not curated.
:::

## Adding a reaction

`smallYeast` has no glycerol kinase, the reaction that phosphorylates glycerol. The gene `YHL032C` (GUT1) encodes it in *S. cerevisiae*. The model contains the four metabolites and not the gene, so the example has a gene table and no metabolite table.

```text title="curation-genes.tsv"
genes	geneShortNames
YHL032C	GUT1
```

```text title="curation-rxns.tsv"
rxnIdx	rxnNames	grRules	lb	ub	eccodes
1	Glycerol kinase	YHL032C	0	1000	2.7.1.30
```

```text title="curation-rxns-coeffs.tsv"
rxnIdx	rxnNames	metNames	comps	coefficient
1	Glycerol kinase	glycerol	c	-1
1	Glycerol kinase	ATP	c	-1
1	Glycerol kinase	glycerol monophosphate	c	1
1	Glycerol kinase	ADP	c	1
```

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
extended = curateModelFromTables(curated, 'none', ...
    'genesInfo', 'curation-genes.tsv', ...
    'rxnsInfo', 'curation-rxns.tsv', 'rxnsCoeffs', 'curation-rxns-coeffs.tsv');
idx = getIndexes(extended, 'R_0001', 'rxns');
equation = constructEquations(extended, 'R_0001');
fprintf('%s: %s\n', extended.rxnNames{idx}, equation{1});
fprintf('bounds [%g %g], rule %s\n', extended.lb(idx), extended.ub(idx), extended.grRules{idx});
fprintf('%d reactions, %d genes\n', numel(extended.rxns), numel(extended.genes));
```

```text
No rxns ids with prefix "R_" currently exist in the model. The first new id will be "R_0001"
Glycerol kinase: ATP[c] + glycerol[c] => ADP[c] + glycerol monophosphate[c]
bounds [0 1000], rule YHL032C
54 reactions, 62 genes
```

The value `'none'` skips the metabolite table.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
result = batch_curate_from_tsv(
    model, genes_tsv="curation-genes.tsv",
    rxns_tsv="curation-rxns.tsv", rxns_coeffs_tsv="curation-rxns-coeffs.tsv",
)
print("added:", result.added_reactions, result.added_genes)

rxn = model.reactions.get_by_id("R_0001")
print(f"{rxn.name}: {rxn.build_reaction_string(use_metabolite_names=True)}")
print(f"bounds {rxn.bounds}, rule {rxn.gene_reaction_rule}")
print(f"{len(model.reactions)} reactions, {len(model.genes)} genes")
```

```text
added: ['R_0001'] ['YHL032C']
Glycerol kinase: ATP + glycerol --> ADP + glycerol monophosphate
bounds (0.0, 1000.0), rule YHL032C
54 reactions, 62 genes
```

A table that is not passed is skipped.
:::
::::

:::{admonition} Troubleshooting
:class: warning

- The names do not match. A trailing space, a different capitalisation or `name[comp]` with the wrong compartment makes the row add a duplicate entity and leaves the intended entity uncurated.
- Reactions are matched by the sign and the size of their coefficients. A reaction that is written in reverse, or with scaled coefficients, is added as a second reaction. Bounds are not compared, so a row that differs from a reaction of the model in its bounds alone overwrites that reaction.
- The identifier prefix is wrong. The default is `M_` and `R_`. On a model with `s_` and `r_`, the additions are correct and their identifiers differ from all others in the model.
- Changes are not recorded. Commit the tables together with the model.
:::

## See also

- [Editing an existing model](editing.md): the same changes, one call at a time.
- [Quality control](quality-control.md): checking the result of a curation pass.
- [Reading and writing models](io.md): the Excel format, the other tabular format for models.
