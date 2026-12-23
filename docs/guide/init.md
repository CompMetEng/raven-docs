# Context-specific models with ftINIT

A genome-scale model describes everything that an organism can do. ftINIT reduces it to what a given sample (a tissue, a cell line or a condition) appears to do. The input is expression data and a list of metabolic tasks that the result must be able to perform. The legacy method tINIT, which ftINIT replaces, extracts models in the same way for models that were built with it.

The workflow uses Human-GEM and the RNA-seq data that Human-GEM provides, in both toolboxes.

## Choice of method

ftINIT is the recommended method. The legacy method tINIT (`getINITModel`) exists in MATLAB only and reproduces models that were built with it. It gives the notice `RAVEN:legacyMethod` once per session, which `warning('off','RAVEN:legacyMethod')` silences.

## Reference run

The outputs that use Human-GEM come from runs made by hand in October and November 2026, with Human-GEM commit `6812be2a`, Gurobi 13.0.1 and four cores. In Python, the Gurobi library is most likely the one of gurobipy 13.0.3. Preparation took 47 minutes in MATLAB and 37 minutes in Python, so the workflow that runs the examples ([About the examples](index.md#about-the-examples)) does not repeat it. The [Human-GEM guide](https://sysbiochalmers.github.io/Human-GEM-guide/gem_extraction/) presents the same workflow in MATLAB and compares the extracted models.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `prepINITModel` | `prep_init_model` | preparation of the template, once |
| `parseTaskList` | `parse_task_list` | the tasks that the extracted model must satisfy |
| `getINITSteps` | `get_init_steps` | the step definitions (`1+0`, `1+1`, …) |
| `ftINIT` | `ftinit` | the staged extraction |
| step of `ftINIT` (`scoreModel`) | `score_reactions_from_genes` | reaction scores, from expression or HPA data (MATLAB) or from gene scores (Python) |
| no equivalent | `gene_scores_from_expression` | expression to gene scores |
| `getINITModel` | no equivalent | the legacy tINIT method, for reproducing models built with it |
| `ftINIT` (`removeGenes`) | `ftinit` (`remove_genes`) | remove negative-scoring genes from the gene-protein-reaction rules (GPRs) of the result |
| `parseHPA`, `parseHPArna` | `parse_hpa`, `parse_hpa_rna` | read Human Protein Atlas (HPA) files |
| no equivalent | `hpa_gene_scores`, `rna_gene_scores` | HPA levels or transcripts per million (TPM) to gene scores |
| `checkTasks` | `check_tasks` | confirm that the result performs the tasks |

## Setup

Human-GEM provides everything except the toolbox:

<!-- run-examples: skip -->

```bash
git clone --depth=1 https://github.com/SysBioChalmers/Human-GEM.git
```

| File | Content |
|---|---|
| `model/Human-GEM.mat` (or `.xml`, `.yml`) | the template: 12 748 reactions, 2 870 genes |
| `model/reactions.tsv` | reaction annotations, including which reactions are spontaneous |
| `data/metabolicTasks/metabolicTasks_Essential.txt` | 57 tasks that the extracted model must pass |
| `data/datasets/Hart2015_RNAseq.txt` | TPM for five cell lines: DLD1, GBM, HCT116, HELA, RPE1 |

Both extractions are mixed-integer problems. Without Gurobi, both toolboxes use HiGHS by default. HiGHS and GLPK both built models of Human-GEM. The models differed from those of Gurobi by a median of 114 to 171 reactions, and two Gurobi builds with different seeds by 125 ([ftINIT with the free solvers](../parameter-tuning/studies/ftinit-determinism.md#free-solvers)).

The scheduled runs of a series have their own time limits. The limits are 120 s and 5000 s, plus a first run of 5 s in the last step of `1+1` and `2+1`, and 10000 s for `full`, which runs once.

Both toolboxes pass these limits to every solver. In Python, the argument `time_limit` sets an upper limit for each run, and a run keeps its own limit when that is shorter.

## Template preparation

The preparation finds the task-essential reactions, classifies every reaction into categories that do not depend on omics data, merges linear stretches, and rescales the stoichiometry to a narrower range of coefficients. Without the rescaling, builds with a proven gap were infeasible in raven-toolbox ([Reproducibility of ftINIT](../parameter-tuning/studies/ftinit-determinism.md#scaling-of-the-stoichiometry)). The preparation depends on the template and the task list, so it is done once and reused for every sample.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
load('Human-GEM/model/Human-GEM.mat');          % the struct is called humanGEM
tasks = parseTaskList('Human-GEM/data/metabolicTasks/metabolicTasks_Essential.txt');

% spontaneous reactions are flagged in the model's own annotation table
tsv   = readtable('Human-GEM/model/reactions.tsv', 'FileType', 'text', 'Delimiter', '\t');
spont = tsv.rxns(tsv.spontaneous == 1);

prepData = prepINITModel(humanGEM, tasks, 'spontRxnNames', spont, 'extComp', 'e');
save('prepData.mat', 'prepData', '-v7.3');
file = dir('prepData.mat');
fprintf('prepData.mat: %.0f MB\n', file.bytes / 2^20);
```

```text
prepData.mat: 174 MB
```

Human-GEM has a wrapper, `prepHumanModelForftINIT`, which reads those two files. It needs Human-GEM 2.0.1 or later.
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
import time

import cobra
import pandas as pd
from cobra.io import read_sbml_model

from raven_toolbox.init import prep_init_model
from raven_toolbox.tasks import parse_task_list

cobra.Configuration().processes = 1     # see the note below

start = time.time()
model = read_sbml_model("Human-GEM/model/Human-GEM.xml")
print(f"load {time.time() - start:.0f}s")
model.solver = "gurobi"
tasks = parse_task_list("Human-GEM/data/metabolicTasks/metabolicTasks_Essential.txt")

# spontaneous reactions are flagged in the model's own annotation table
tsv = pd.read_csv("Human-GEM/model/reactions.tsv", sep="\t")
spont = tsv.loc[tsv["spontaneous"] == 1, "rxns"].tolist()

start = time.time()
prep = prep_init_model(model, tasks, ext_comp="e", spontaneous=spont)
print(f"prep_init_model {time.time() - start:.0f}s")
```

```text
load 11s
prep_init_model 2216s
```

Reading Human-GEM from the Systems Biology Markup Language (SBML) file alone takes about 11 seconds. Three settings affect the run:

- `prep_init_model` takes the argument `processes`, which defaults to 1, and its `simplify_model` passes follow `cobra.Configuration().processes`, which starts worker processes by default. The Python run above used `processes = 1`. Where worker processes are not permitted (a locked-down Windows machine, some continuous integration (CI) runners), the default fails with `PermissionError: [WinError 5] Access is denied`, and `processes = 1` removes the parallelism and allows the run to finish.
- `essential_cache_path` caches the slow search for task-essential reactions, so a second preparation of the same template skips it.
- `solve_time_limit` (seconds, default none) limits each solve of that search. The `time_limit` of the ftINIT steps does not cover it. On GLPK each knock-out solve of Human-GEM takes several seconds and the growth tasks of its task list need over 100 solves each, so the search ran for about 2 hours there; Gurobi is much faster. With `verbose=True`, a progress line appears every 25 knock-out solves. A solve that reaches the limit does not count its reaction as essential, and one warning per task gives how many were cut off.
:::
::::

:::{difference} Preparation takes 47 minutes in MATLAB and 37 minutes in Python
The two preparations were separate jobs on the same node type with four cores each. The MATLAB run used the default of `prepINITModel` for `runParallel`, which is serial, and the Python run used `processes = 1`, so the two times compare the complete runs.
:::

:::{admonition} Spontaneous reactions
:class: note

The list of spontaneous reactions is passed to the preparation. The series `1+1` and `2+1` do not score the listed reactions, so the data do not remove them. The series `1+0` and `2+0` also leave the transport reactions without a gene rule unscored, so the list changes little there. The series `full` scores every reaction and does not use the list. A listed reaction that is merged with its linear neighbours can still be removed together with them. Other reactions without a gene rule are kept where the optimisation needs them, so they can differ between samples. In Human-GEM, `spontaneous` marks reactions that need no enzyme. These include diffusion: transport between cytosol and nucleus through the nuclear pores, and gases and water (O2, CO2, H2O, NH3, H2O2, NO, H2S) crossing membranes. Without the list, `1+1` can remove such transports in some samples, and the model then uses other pathways. Without the transport of dCTP into the nucleus, for example, deoxycytidine kinase (DCK) becomes essential for DNA synthesis, which is an artefact of the extraction.
:::

## Expression data

In MATLAB, the expression data are one struct with the genes, the sample names, and a matrix of levels with genes in the rows and samples in the columns. Its field `threshold` is the level above which a gene counts as expressed. The default is 1, for levels in TPM ([Expression reference in ftINIT](../parameter-tuning/studies/ftinit-expression-reference.md)). In Python, `gene_scores_from_expression` takes a mapping from genes to levels and the argument `reference`, which is one level for all genes or a mapping with a level per gene.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
tbl = readtable('Human-GEM/data/datasets/Hart2015_RNAseq.txt', ...
    'FileType', 'text', 'Delimiter', '\t');

arrayData.genes     = tbl.gene;
arrayData.tissues   = tbl.Properties.VariableNames(2:end)';
arrayData.levels    = table2array(tbl(:, 2:end));
arrayData.threshold = 1;
fprintf('%d genes x %d samples\n', numel(arrayData.genes), size(arrayData.levels, 2));
```

```text
18687 genes x 5 samples
```
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
import pandas as pd

from raven_toolbox.init import gene_scores_from_expression, score_reactions_from_genes

tpm = pd.read_csv("Human-GEM/data/datasets/Hart2015_RNAseq.txt", sep="\t", index_col="gene")
print(f"{tpm.shape[0]} genes x {tpm.shape[1]} samples")

gene_scores = gene_scores_from_expression(tpm["HCT116"].to_dict(), reference=1.0)
rxn_scores = score_reactions_from_genes(model, gene_scores)
```

```text
18687 genes x 5 samples
```

Scoring has two steps. `gene_scores_from_expression` scores the genes, and `score_reactions_from_genes` maps the result through the gene rules. Any other source of gene scores (HPA through `hpa_gene_scores`, proteomics or a curated list) can therefore feed the second step.
:::
::::

The score of a gene is 5·ln(level / reference), clamped to [−5, 10]. The reference level is `threshold` (Python `reference`). With a reference of 1 TPM, all genes above 7.4 TPM score 10 and all genes below 0.37 TPM score −5. A gene at its reference scores zero. A reaction with a score of zero gets −0.1 before the optimisation, which is a weak reason to remove it.

One level for all genes suits models that are built from TPM values one by one, at different times or from few samples, because each model depends on its own sample only. The mean of each gene over the samples suits a question about the differences between the samples. It is set with `arrayData.threshold = mean(arrayData.levels, 2, 'omitnan')` (Python `reference=tpm.mean(axis=1).to_dict()`). Every model then depends on all samples in the table, so the same table is used for each model and reported with the result. A threshold in place of the mean changed 1950 to 3056 reactions of a model, about as many as another cell line ([Expression reference in ftINIT](../parameter-tuning/studies/ftinit-expression-reference.md)).

::::{python} The example shows the clamp on three genes.
<!-- run-examples: skip -->

```python
print(gene_scores_from_expression({"a": 12.0, "b": 0.5, "c": 3.0}, reference=3.0))
```

```text
{'a': 6.931471805599453, 'b': -5.0, 'c': 0.0}
```

`b` computes to −8.96 and is returned at the floor.
::::

### Scores from the Human Protein Atlas

A transcript table is one source of gene scores, and the Human Protein Atlas is another. Both toolboxes read it directly. [`hpa-sample.tsv`](../data/hpa-sample.tsv) is an excerpt of ten rows in the proteomics format of HPA, with the six columns that the parsers expect and five human genes in two tissues. The levels are chosen so that every category occurs. A complete file is `normal_tissue.tsv` from [proteinatlas.org](https://www.proteinatlas.org/about/download).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
hpaData = parseHPA('hpa-sample.tsv');
fprintf('%d genes, %d tissue/cell-type columns\n', ...
    numel(hpaData.genes), numel(hpaData.tissues));
fprintf('levels: %s\n', strjoin(hpaData.levels, ', '));
```

```text
5 genes, 3 tissue/cell-type columns
levels: High, Low, Medium, Not detected
```

`parseHPA` returns a struct. `genes` and `geneNames` hold the Ensembl identifiers and the symbols. `tissues` and `celltypes` are parallel arrays with one entry per combination of tissue and cell type. `gene2Level` is a sparse matrix of genes by combination, and its values are indices into `levels`.

The argument `version` is accepted and ignored, because the format is inferred from the column headers. `hpaData` is what `ftINIT` takes as its fourth positional argument, instead of or together with `transcrData`.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.init import parse_hpa

hpa = parse_hpa("hpa-sample.tsv")
print(hpa.df.shape[0], "rows")
print("tissues:", hpa.tissues())
print("cell types in liver:", hpa.celltypes("liver"))
print("levels:", sorted(hpa.df["level"].unique()))
```

```text
10 rows
tissues: ['kidney', 'liver']
cell types in liver: ['bile duct cells', 'hepatocytes']
levels: ['High', 'Low', 'Medium', 'Not detected']
```

`parse_hpa` returns an `HPAData` that wraps a pandas DataFrame in `.df`, with one row per gene, tissue and cell type and the columns `gene_id`, `gene_name`, `tissue`, `celltype`, `level` and `reliability`. Ordinary grouping and filtering apply before anything becomes a score. `tissues()` and `celltypes()` return the corresponding lists.
:::
::::

### Levels to numbers

HPA reports a category, so a level becomes a number before it is used in scoring.

::::{python} In MATLAB, `scoreModel` takes `hpaData` and applies the mapping internally.
```python
from raven_toolbox.init import HPA_LEVEL_SCORES, hpa_gene_scores

print(HPA_LEVEL_SCORES)

scores = hpa_gene_scores(hpa, tissue="liver")
for gene, score in sorted(scores.items()):
    print(f"  {gene}  {score:+.1f}")
```

```text
{'High': 20.0, 'Medium': 15.0, 'Low': 10.0, 'None': -8.0, 'Not detected': -8.0, 'Strong': 20.0, 'Moderate': 15.0, 'Weak': 10.0, 'Negative': -8.0}
  ENSG00000067225  +20.0
  ENSG00000106633  +15.0
  ENSG00000111640  +20.0
  ENSG00000156515  +10.0
  ENSG00000159399  -8.0
```

The mapping is available as `HPA_LEVEL_SCORES`.
::::

Both vocabularies are covered, `High`, `Medium`, `Low` and `Not detected` for expression and `Strong`, `Moderate`, `Weak` and `Negative` for antibody staining, and the corresponding terms score the same (20, 15, 10 and -8). `hpaLevelScores` (Python `level_scores=`) replaces the mapping.

A negative score is a statement. `Not detected` scores -8, which pushes a reaction towards exclusion. A gene that is absent from the tissue gets no score (`NaN` in MATLAB, omitted from the result in Python) and is ignored in the gene rule. A reaction in which no gene has a score gets `noGeneScore` (Python `no_gene_score`), which is -2 by default. The two cases give different models.

### One gene in several cell types

A tissue has several cell types, and a gene can be measured differently in each. `PKM` (`ENSG00000067225`) in the excerpt is `High` in hepatocytes and `Low` in bile duct cells.

::::{python} In MATLAB, `scoreModel` combines the cell types as set by `multipleCellScoring`.
```python
best = hpa_gene_scores(hpa, tissue="liver", multiple_celltype="best")
average = hpa_gene_scores(hpa, tissue="liver", multiple_celltype="average")
print(f"PKM  best {best['ENSG00000067225']:+.1f}, "
      f"average {average['ENSG00000067225']:+.1f}")
```

```text
PKM  best +20.0, average +15.0
```
::::

`'max'` (Python `"best"`) takes the maximum (+20.0 for `PKM` in the excerpt) and is the default. `'average'` (Python `"average"`) takes the mean (+15.0). The maximum describes the capacity of the tissue, and the mean describes its activity across cells. `celltype` (Python `celltype=`) selects one cell type, and the choice then does not arise.

`parseHPArna` (Python `parse_hpa_rna`) reads the RNA-seq file, which has one row per gene and tissue. The required columns are `Gene`, `Gene name`, `Tissue` (or `Sample`) and `TPM` (or `Value`). The TPM values are quantities, so `scoreModel` (Python `rna_gene_scores`) applies the logarithmic rule of the expression data. Both sources end as a mapping from genes to scores, which `scoreModel` (Python `score_reactions_from_genes`) applies to the gene rules.

## Extraction for one sample

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
contextModel = ftINIT(prepData, 'HCT116', [], [], ...
    'transcrData', arrayData, ...
    'INITSteps', getINITSteps([], '1+0'));
fprintf('%d rxns, %d genes\n', numel(contextModel.rxns), numel(contextModel.genes));
```

```text
9544 rxns, 1785 genes
```

Two mistakes in the arguments give an error that does not always name the argument:

- `hpaData` is the fourth positional argument. When it is skipped, the string `'transcrData'` is taken as `hpaData`, and the expression struct is assigned to `transcrData` by position.
- The name of the step list is `'INITSteps'`. A misspelled name next to a correct one stops with the error `Unknown option` and a list of the options. A misspelled name alone is taken as a positional value, and the error message does not name it.
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
from raven_toolbox.init import ftinit

context = ftinit(prep, rxn_scores=rxn_scores, series="1+0", gene_scores=gene_scores)
print(len(context.reactions), "reactions,", len(context.genes), "genes")
```

```text
9543 reactions, 1783 genes
```

`ftinit` takes the reaction scores in `rxn_scores`. With `tissue` and `hpa` or `transcr` instead, it calculates the scores itself, as `ftINIT` does in MATLAB. `gene_scores` is optional and removes negative-scoring genes from the gene rules that remain. `fill_gaps=False` skips the task repair.
:::
::::

### Series `1+0` and `1+1`

`1+0` runs one optimisation. It does not score the exchange and spontaneous reactions, or the transport and extracellular reactions without a gene rule. These reactions stay in the extracted model whatever the data say, except where they are merged with linear neighbours that are removed. `1+1`, the default of both toolboxes, adds a second optimisation that can remove the transport and extracellular reactions. The run shown uses `1+0`. It gives 12 748 → 9 543 reactions and 2 870 → 1 783 genes in Python (124 seconds), and 12 748 → 9 544 reactions and 2 870 → 1 785 genes in MATLAB (797 seconds).

## Checking the extracted model

An extracted model is a hypothesis. The first check is the set of tasks that the model was built to satisfy, which is also the cheapest check.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
taskReport = checkTasks(contextModel, [], 'taskStructure', tasks);
```

```text
[Warning: Exchange metabolites should normally not be removed from the model
when using checkTasks. Inputs and outputs are defined in the task file instead.
Use importModel(file,false) to import a model with exchange metabolites
remaining] 
PASS: [GR] Growth on Ham's media (biomass production)
PASS: [BS] Heme biosynthesis
PASS: [BS] FAD synthesis from riboflavin
...
```

The full report lists 57 tasks, and all 57 pass. The output above shows its first lines.
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
from raven_toolbox.tasks import check_tasks

report = check_tasks(context, tasks)
print(sum(1 for result in report if result.passed), "of", len(report), "tasks pass")
```

```text
57 of 57 tasks pass
```
:::
::::

The result is compared with the template and with the other samples. A difference of fewer than about 150 reactions between two models of Human-GEM has no meaning, because two Gurobi builds from the same data with different seeds differ by about 100 to 150 reactions ([Reproducibility of ftINIT](../parameter-tuning/studies/ftinit-determinism.md)). Models that are compared are built with the same solver. [Quality control](quality-control.md) covers the structural checks, and the [GEM comparison](https://sysbiochalmers.github.io/Human-GEM-guide/gem_comparison/) of the Human-GEM guide covers the comparison of many extracted models.

:::{admonition} Troubleshooting
:class: warning

- The identifiers do not match. Human-GEM and `Hart2015_RNAseq.txt` both use ENSEMBL identifiers, so the workflow has no mapping step. Expression data with symbols or systematic names needs a mapping. A few genes are scored and checked against the floor before the preparation of 37 to 47 minutes starts.
- The template is prepared again for every sample. The preparation depends on the template and the tasks. It is done once, saved and reused, which is possible because preparation and extraction are separate.
- Gurobi is not available. Both extractions are mixed-integer problems, and HiGHS is then the default solver ([ftINIT with the free solvers](../parameter-tuning/studies/ftinit-determinism.md#free-solvers)).
- The task list is missing. Without a task list there is nothing to repair against, and the extraction can remove capabilities that were never checked.
:::

## See also

- [Human-GEM guide: GEM extraction using ftINIT](https://sysbiochalmers.github.io/Human-GEM-guide/gem_extraction/): the same workflow in MATLAB, maintained with the model.
- [Human-GEM guide: extraction from single-cell data](https://sysbiochalmers.github.io/Human-GEM-guide/gem_extraction_sc/).
- [Quality control](quality-control.md): checking the model that results.
