# Reading and writing models

The page covers reading and writing of SBML, RAVEN YAML and Excel files, and writing of the directory layout of a Git-maintained model repository. [YAML file format](../yaml-format.md) describes the content of a YAML model file.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `importModel` | `read_sbml_model` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | read SBML |
| `exportModel` | `write_sbml_model` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | write SBML |
| `readYAMLmodel` | `read_yaml_model` | read RAVEN YAML |
| `writeYAMLmodel` | `write_yaml_model` | write RAVEN YAML |
| `exportToExcelFormat` | `export_to_excel` | write the RAVEN Excel format |
| `exportForGit` | `export_for_git` | write a Standard-GEM repository layout |

The function is chosen by the file format. RAVEN YAML keeps the fields that [YAML file format](../yaml-format.md) lists. SBML is the format that other tools read, and `exportModel` in MATLAB writes no SMILES, no metabolite notes and no origin of a metabolite or reaction (`metFrom`, `rxnFrom`) to it. The formats also differ in how identifiers are encoded and in how readable the file is, as [Identifier mangling](#identifier-mangling) and [Spreadsheets](#spreadsheets) show.

## Setup

The examples use two models from [`docs/data/`](../data/README.md): `smallYeast.yml` (RAVEN YAML, 44 kB) and yeast-GEM v9.1.0, as `yeast-GEM.xml` (SBML) and `yeast-GEM.yml` (RAVEN YAML).

## Reading a model

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
modelSmall = readYAMLmodel('smallYeast.yml');
modelYeast = importModel('yeast-GEM.xml');

fprintf('%s %d reactions\n', modelSmall.id, numel(modelSmall.rxns));
fprintf('%s %d reactions\n', modelYeast.id, numel(modelYeast.rxns));
```

```text
[Warning: The following fields have prefixes removed from all entries. If this is undesired, run importModel with removePrefix as false. Example: importModel('filename.xml',[],false);]
[Warning: The following MIRIAM strings are associated to more than one unique metabolite name: bigg.metabolite/ficytb5 bigg.metabolite/hdd2coa bigg.metabolite/pail_cho bigg.metabolite/pchol_cho bigg.metabolite/succ bigg.metabolite/tchola chebi/CHEBI:138108 chebi/CHEBI:17140 chebi/CHEBI:18097 ...and 23 more]
smallYeast 53 reactions
yeastGEM_v9.1.0 4102 reactions
```

Both warnings are informational, and the read continues. The first lists the fields from which `importModel` removed a prefix (`R_`, `M_`, `G_` or `C_`). The list is empty here, because the identifiers of yeast-GEM have no prefix. A prefix is removed when every identifier of that type has it, and `removePrefix` set to `false` keeps it. The second warning lists the database identifiers that the model gives to several metabolites with different names.

`importModel` reads SBML Level 3 Version 1 with FBC version 2 and raises an error for older files. The [RAVEN 3 migration guide](../raven3-migration/formats-and-reconstruction.md#sbml-io) covers files that are rejected.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.io import read_sbml_model

from raven_toolbox.io import read_yaml_model

small = read_yaml_model("smallYeast.yml")
yeast = read_sbml_model("yeast-GEM.xml")

print(small.id, len(small.reactions), "reactions")
print(yeast.id, len(yeast.reactions), "reactions")
```

```text
smallYeast 53 reactions
yeastGEM_v9__46__1__46__0 4102 reactions
```

`read_sbml_model` is the reader of cobrapy and removes the SBML prefixes `R_`, `M_` and `G_`. `read_yaml_model` is the reader of raven-toolbox. Both return a `cobra.Model`. yeast-GEM read from YAML also has SMILES and Gibbs energies, which its SBML file does not contain. A database identifier with one value is a list in a model from YAML and a string in a model from SBML. `read_yaml_model` reads gzipped files directly and accepts the current YAML layout and the older RAVEN layout, so an archived model needs no conversion.
:::
::::

yeast-GEM gives 32 of its 3929 database identifiers to several metabolites with different names. These identifiers do not identify one metabolite when two models are matched on annotations.

The identifier of yeast-GEM read from SBML differs between MATLAB and Python. [Identifier mangling](#identifier-mangling) explains the difference.

## Identifier mangling

SBML identifiers are XML names and cannot contain a dot. When a file is written, every character in the identifiers of reactions, metabolites and genes other than a letter, digit or underscore is encoded as its ASCII code between double underscores, and a dot becomes `__46__`. RAVEN also encodes the model identifier. `write_sbml_model` of cobrapy leaves out a model identifier that contains a dot. The code is stored in the file, and the toolboxes differ in whether they decode it on reading.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
disp(modelYeast.id);        % from yeast-GEM.xml
modelFromYaml = readYAMLmodel('yeast-GEM.yml');
disp(modelFromYaml.id);     % same release, unencoded
```

```text
yeastGEM_v9.1.0
yeastGEM_v9.1.0
```

`importModel` decodes every `__NN__` in reactions, metabolites, compartments, genes, gene rules and the model identifier, so a round trip through SBML returns the original identifiers.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
print("from SBML:", yeast.id)

from_yaml = read_yaml_model("yeast-GEM.yml")
print("from YAML:", from_yaml.id)
print("same size:", len(from_yaml.reactions) == len(yeast.reactions))
```

```text
from SBML: yeastGEM_v9__46__1__46__0
from YAML: yeastGEM_v9.1.0
same size: True
```

The same release read from SBML and from YAML reports two model identifiers. `model.name` is the same.
:::
::::

:::{difference} MATLAB decodes the model identifier and Python leaves it encoded
`importModel` decodes the model identifier together with all other identifiers. cobrapy decodes the identifiers of reactions, metabolites and genes and leaves the model identifier encoded.
:::

## Read time by format

In Python, SBML is read faster than YAML, and in MATLAB the reverse holds. Reading yeast-GEM took 8 s from SBML and 32 s from YAML in Python, and 17 s from SBML and 3 s from YAML in MATLAB R2024b. The times come from one computer, with RAVEN commit `efae685` and raven-toolbox commit `ccddaa5`. The format follows from what the file is needed for: a readable difference between versions, or the RAVEN-specific fields that YAML preserves. A script that uses most of its time to read the file runs faster with the format that its toolbox reads quickly.

## Writing a model

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
writeYAMLmodel(modelSmall, 'smallYeast-copy.yml');
exportModel(modelSmall, 'smallYeast.xml');

roundtrip = importModel('smallYeast.xml');
fprintf('%d %d %d\n', numel(roundtrip.rxns), numel(roundtrip.mets), ...
    numel(roundtrip.genes));
```

```text
[Warning: The following fields have one or more entries that do not start with a letter or _ (conflicting with SBML specifications). Prefixes are added to all entries in those fields:]
Document written
[Warning: The following fields have prefixes removed from all entries. If this is undesired, run importModel with removePrefix as false. Example: importModel('filename.xml',[],false);]
53 52 61
```

SBML requires that an identifier starts with a letter or an underscore. `exportModel` adds a prefix to a whole field when one identifier in it does not, and `importModel` removes it again. The two warnings list the fields concerned, and no field is listed here because all identifiers of the model start with a letter. `neverPrefix` set to `true` suppresses the prefix, and the file is then not valid SBML.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.io import write_sbml_model

from raven_toolbox.io import write_yaml_model

write_yaml_model(small, "smallYeast-copy.yml")
write_sbml_model(small, "smallYeast.xml")

roundtrip = read_sbml_model("smallYeast.xml")
print(len(roundtrip.reactions), len(roundtrip.metabolites), len(roundtrip.genes))
```

```text
53 52 61
```

`write_sbml_model` of cobrapy has no argument for sorting, so a stable SBML file needs the sort on a copy first: `write_sbml_model(sort_identifiers(small.copy()), path)`, with `sort_identifiers` from `raven_toolbox.utils`. It writes no subsystems for a model that was read from YAML. `export_for_git` with `formats=("xml",)` sorts the copy and writes the subsystems and the model identifier ([Exporting for a model repository](#exporting-for-a-model-repository)).
:::
::::

Both toolboxes write the reactions in the order of the model, so a reaction inserted near the start shifts every line after it. After sorting, the difference of a one-reaction change is confined to that reaction.

`writeYAMLmodel` (Python `write_yaml_model`) takes the argument `sortIds` (Python `sort_ids`), which sorts the written content and leaves the model unchanged. `exportToExcelFormat` (Python `export_to_excel`) takes it as well. For SBML, `exportModel` in MATLAB has the argument and `write_sbml_model` in Python does not.

## Spreadsheets

The Excel format is an export for reading. It has five sheets (reactions, metabolites, compartments, genes and the metadata of the model) and leaves out SMILES, metabolite notes, proteins and Gibbs energies.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
exportToExcelFormat(modelSmall, 'fileName', 'smallYeast.xlsx');
fprintf('%s\n', strjoin(sheetnames('smallYeast.xlsx'), ', '));
```

```text
RXNS, METS, COMPS, GENES, MODEL
```

`exportToExcelFormat` writes `.xlsx` files and raises an error for any other extension, including a bare directory path. The [RAVEN 3 migration guide](../raven3-migration/formats-and-reconstruction.md#excel-io) covers scripts that pass a directory.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import export_to_excel

export_to_excel(small, "smallYeast.xlsx")

from openpyxl import load_workbook

print(load_workbook("smallYeast.xlsx").sheetnames)
```

```text
['RXNS', 'METS', 'COMPS', 'GENES', 'MODEL']
```

`export_to_excel` needs the `excel` extra (`pip install "raven-toolbox[excel]>=3.0.0b1"`). For other tables, pandas over the collections of the model covers the export.
:::
::::

For an enzyme-constrained model, the sheets ENZYMES and ENZRXNS are added.

No importer exists for the Excel format. `curateModelFromTables` (Python `batch_curate_from_tsv`) reads curated tab-delimited tables and applies the edits to an existing model, and it does not build a model from scratch.

Neither toolbox exports a whole model as tab-delimited files. The sole such output is the reaction table that `exportForGit` (Python `export_for_git`) writes as its `txt` format.

## Exporting for a model repository

A Git-maintained model repository (yeast-GEM, Human-GEM and the models built from `standard-GEM`) keeps the model in several formats under `model/`. A release is then usable without a toolbox, and a pull request shows a readable difference. Both toolboxes write that layout: one subdirectory per format and a `dependencies.txt` with the versions of the software that wrote the files.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
exportForGit(modelSmall, 'prefix', 'smallYeast', 'path', 'repo', ...
    'formats', {'yml', 'xml'});

written = dir(fullfile('repo', 'model', '**', '*'));
written = written(~[written.isdir]);
fprintf('%s\n', strjoin(sort({written.name}), ', '));
```

```text
[Warning: The following fields have one or more entries that do not start with a letter or _ (conflicting with SBML specifications). Prefixes are added to all entries in those fields:]
Document written
dependencies.txt, smallYeast.xml, smallYeast.yml
```

`dir` lists names, so the subdirectories with the files do not appear in the output. The files are `repo/model/yml/smallYeast.yml` and `repo/model/xml/smallYeast.xml`.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from pathlib import Path

from raven_toolbox.io import export_for_git

root = export_for_git(small, "repo", prefix="smallYeast", formats=("yml", "xml"))
print(sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()))
```

```text
['dependencies.txt', 'xml/smallYeast.xml', 'yml/smallYeast.yml']
```

`export_for_git` returns the `model/` directory that it wrote. `varname` sets the variable name inside the `.mat` file for repositories that fix one.
:::
::::

The export sorts the identifiers of a copy of the model. Successive releases therefore give a clean difference, and the model that was passed in is unchanged. By default it writes the five formats `mat`, `txt`, `xlsx`, `xml` and `yml`, and the argument `formats` selects a subset. `subDirs=false` (Python `sub_dirs=False`) puts all files in one folder.

`mainBranchFlag` (Python `main_branch_flag`) makes the export fail unless the toolbox is on its main branch, which ties a release to a released toolbox version. In MATLAB, the check also covers GECKO for an enzyme-constrained model. In Python, a pip installation passes the check.

:::{admonition} Troubleshooting
:class: warning

- The SBML writer rejects an identifier. SBML identifiers start with a letter or an underscore. `exportModel` in MATLAB adds a prefix to a whole field when one identifier in it does not. cobrapy always adds the prefixes `R_`, `M_` and `G_`. `importModel` (Python `read_sbml_model`) removes the prefixes on reading.
- The model identifier differs between two copies of the same release. In Python, cobrapy decodes `__46__` in the identifiers of reactions, metabolites and genes and leaves the model identifier encoded, so yeast-GEM read from SBML reports `yeastGEM_v9__46__1__46__0`. The identifier is decoded with `re.sub(r"__(\d+)__", lambda m: chr(int(m.group(1))), model.id)`, or `model.name` is compared.
- The Excel export fails with a missing module. The Python export needs `openpyxl`, which `raven-toolbox[excel]` installs.
- A YAML round trip drops a field. RAVEN YAML holds the RAVEN model fields, and a field that a plugin added outside them is not guaranteed to survive. A text difference of the two files shows the loss.
- A release written with `exportModel` (Python `write_sbml_model`) shows large differences. `exportForGit` (Python `export_for_git`) sorts the identifiers, and `exportModel` (Python `write_sbml_model`) called directly does not by default, so the file is reordered whenever the model is.
:::

## See also

- [Getting started](getting-started.md): the next steps with a loaded model.
- [Guide overview](index.md): the other pages.
- [MATLAB vs Python](../matlab-vs-python.md): the full function mapping, including the functions that resolve to cobrapy.
