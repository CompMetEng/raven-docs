# Annotation

Annotation is the information that a model keeps for software other than a solver. It includes SBO terms, database cross-references, thermodynamic data, SMILES and the mass of a protein. The sections below assign SBO terms, read and edit cross-references, load thermodynamic tables, look up SMILES and calculate the mass of a protein. The [Biomass composition](biomass.md) page covers the biomass pseudoreaction.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `assignSBOterms` | `add_sbo_terms` | label reactions and metabolites with SBO terms |
| `loadDeltaG`, `saveDeltaG` | `load_delta_g`, `save_delta_g` | thermodynamic data in tab-delimited or CSV files |
| `extractMiriam`, `editMiriam` | `Object.annotation` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | read and edit database cross-references |
| no equivalent | `find_met_smiles`, `met_smiles` | SMILES of the metabolites from their names |
| no equivalent | `calculate_mw` | molecular weight of a protein from its sequence |

## Setup

The model is `smallYeast.yml` from [`docs/data/`](../data/README.md). The examples load it once, and the SBO section annotates it.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
small = readYAMLmodel('smallYeast.yml');
fprintf('%d reactions, %d metabolites\n', numel(small.rxns), numel(small.mets));
```

```text
53 reactions, 52 metabolites
```

`assignSBOterms` returns a new struct and leaves its input unchanged.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model

small = read_yaml_model("smallYeast.yml")
print(len(small.reactions), "reactions,", len(small.metabolites), "metabolites")
```

```text
53 reactions, 52 metabolites
```

`add_sbo_terms` changes the model in place.
:::
::::

## SBO term annotation

An SBO term states what a reaction or metabolite is: a transport reaction, an exchange reaction, or a metabolite as opposed to a pseudo-species. Solvers ignore SBO terms, and other software uses them. In Python, cobrapy uses them to recognise exchange reactions. In a model without an extracellular compartment, such as smallYeast, `model.exchanges` and `model.medium` are empty after the terms are added.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
annotated = assignSBOterms(small);
idx = getIndexes(annotated, {'glcIN', 'PGI'}, 'rxns');
sbo = extractMiriam(annotated.rxnMiriams(idx), 'sbo');
fprintf('%s: %s\n', annotated.rxns{idx(1)}, sbo{1});
fprintf('%s: %s\n', annotated.rxns{idx(2)}, sbo{2});
```

```text
glcIN: SBO:0000628
PGI: SBO:0000176
```

RAVEN stores the term as a MIRIAM entry with the namespace `sbo` in `rxnMiriams` and `metMiriams`, and `extractMiriam` reads it.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.annotation import add_sbo_terms

add_sbo_terms(small)
for rid in ("glcIN", "PGI"):
    print(f"{rid}: {small.reactions.get_by_id(rid).annotation['sbo']}")
```

```text
glcIN: SBO:0000628
PGI: SBO:0000176
```

cobrapy stores the term as a string in `annotation["sbo"]` of each object.
:::
::::

`exportModel` (Python `write_sbml_model`) writes the term to SBML as the attribute `sboTerm`.

The terms are assigned from the content of the model:

- A reaction with a single metabolite is an exchange (SBO:0000627) when the metabolite is in an extracellular compartment (`e`, or a compartment named `extracellular`). Otherwise it is a sink (SBO:0000632) when it consumes the metabolite and a demand (SBO:0000628) when it produces it. smallYeast has no extracellular compartment, so its uptake reactions are demands and its output reactions are sinks.
- A reaction in which one metabolite name occurs in more than one compartment is a transport (SBO:0000655). `GROWTH`, which uses acetyl-CoA in `c` and `m`, is labelled as one.
- Every other reaction is a metabolic reaction (SBO:0000176), unless its name marks it as the biomass, maintenance or another pseudoreaction.

Nothing is inferred beyond what the stoichiometry supports. On a model with wrong compartments, the assignment propagates the error and does not detect it.

## Cross-reference and thermodynamic annotation

Database cross-references are stored in MIRIAM form as a namespace and an identifier, for example `chebi/CHEBI:15589`. RAVEN keeps them in `metMiriams` and `rxnMiriams`. `extractMiriam` reads them, and `editMiriam` changes one without affecting the others. cobrapy keeps the same information in the `annotation` dictionary of each object, which is read and written as an ordinary dictionary. [Reading and writing models](io.md) covers how both forms survive a round trip.

Thermodynamic data is kept in a separate file. `loadDeltaG` (Python `load_delta_g`) reads tab-delimited or CSV files of standard Gibbs free energies onto the metabolites and reactions, and `saveDeltaG` (Python `save_delta_g`) writes them. The delimiter is a tab by default and a comma for a file with the extension `.csv`. A table can have a placeholder for a missing value, such as 10000000 in the tables of yeast-GEM v9.1.0 (777 of 4102 reactions and 316 of 2748 metabolites). The functions store it as a number, so remove these rows before loading. Keeping the data in a table file lets a thermodynamics run be versioned and reviewed apart from the model and be applied again after the model changes.

## Names and sequences

Two properties follow from what a model already holds. A metabolite name leads to a structure, and a protein sequence leads to a mass.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

RAVEN stores SMILES in the field `metSmiles` and has no function that looks them up. It has no function that computes the molecular weight of a protein either. `getBiomassFractions` converts the metabolites of the biomass pseudoreactions to grams with the molecular weights from their formulas.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import cobra
from pathlib import Path
from raven_toolbox.annotation import find_met_smiles, met_smiles
from raven_toolbox.utils.protein import calculate_mw

small = cobra.Model("small")
small.add_metabolites([
    cobra.Metabolite("etoh_c", name="ethanol", compartment="c"),
    cobra.Metabolite("etoh_e", name="ethanol", compartment="e"),
])
Path("smiles-cache.tsv").write_text("ethanol\tCCO\n")
find_met_smiles(small, cache_path="smiles-cache.tsv")
print([met_smiles(m) for m in small.metabolites])

ubiquitin = ("MQIFVKTLTGKTITLEVEPSDTIENVKAKIQDKEGIPPDQQRLIFAGKQLEDGRTLSDYNIQKESTLHLVLRLRGG")
print(f"ubiquitin: {calculate_mw(ubiquitin):.1f} g/mol")
```

```text
['CCO', 'CCO']
ubiquitin: 8564.7 g/mol
```

`find_met_smiles` looks up each metabolite name in a cache file and then in [PubChem](https://pubchem.ncbi.nlm.nih.gov/), and adds the SMILES to every metabolite with that name. A metabolite that already has a SMILES is skipped. New results are added to the cache file. The example has the name in the cache and sends no request. `skip_prefixes` leaves out names such as those of enzyme pseudo-metabolites. A name can match the wrong compound, so check the results. `met_smiles` returns the SMILES of a metabolite, as a string after `find_met_smiles` and as a list in a model that was read back from a file.

`calculate_mw` returns the average mass of the protein in g/mol.
:::
::::

:::{admonition} Troubleshooting
:class: warning

- SBO terms are used as a validation. They record what the model already implies. Downstream software uses them, and they do not check the model.
:::

## See also

- [Biomass composition](biomass.md): the biomass pseudoreaction, its fractions and the maintenance terms.
- [Reading and writing models](io.md): how annotation survives a round trip through SBML and YAML.
