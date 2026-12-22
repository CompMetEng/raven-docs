# Engineering targets

Two questions underlie most strain design: which reactions have to change for the cell to make more of a product, and which metabolites are most affected by a transcriptional response. FSEOF (flux scanning based on enforced objective flux) answers the first from the stoichiometry alone. Reporter metabolites answer the second from expression data.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `FSEOF` | `fseof` | reactions whose flux follows an enforced product formation |
| `reporterMetabolites` | `reporter_metabolites` | metabolites around which transcription changes |

## Setup

The model is `smallYeast.yml` with glucose and oxygen open, and the model grows. Uptake in this model is a positive flux through a `=> metabolite` reaction, and the upper bound opens it.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('smallYeast.yml');
model = setParam(model, 'ub', {'glcIN', 'o2IN'}, [1 1000]);
model = setParam(model, 'obj', 'biomassOUT', 1);
sol = solveLP(model);
fprintf('growth %.4f /h\n', sol.f);
```

```text
growth 0.1222 /h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model

model = read_yaml_model("smallYeast.yml")
model.reactions.get_by_id("glcIN").upper_bound = 1.0
model.reactions.get_by_id("o2IN").upper_bound = 1000.0
model.objective = "biomassOUT"
print(f"growth {model.slim_optimize():.4f} /h")
```

```text
growth 0.1222 /h
```
:::
::::

## Reactions that follow the product

FSEOF forces the product exchange to carry more flux in each step, maximises growth at each step, and records the flux of every other reaction. A reaction whose absolute flux rises with the enforced product is a candidate for amplification. A reaction whose absolute flux falls is listed as a knockdown target, or as a knockout target when its last flux is zero. Growth also falls during the scan, so most reactions that supply biomass are in these two lists. Such a reaction is a candidate only when it also competes with the product for carbon or cofactors. The product here is ethanol, `ethOUT`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
targets = FSEOF(model, 'biomassOUT', 'ethOUT', 'outputFile', tempname());
fprintf('%d amplification target(s) of %d reactions\n', ...
    sum(targets.logical), numel(model.rxns));
```

```text
12 amplification target(s) of 53 reactions
```

`targets.logical` flags the amplification targets, as does `targets.amplify`, and `targets.knockdown` and `targets.knockout` hold the others.

`outputFile` keeps the per-reaction table out of the command window, and the table is printed there without it.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.analysis import fseof

result = fseof(model, target_rxn="ethOUT", biomass_rxn="biomassOUT")
amplify = (result.targets.target_type == "amplify").sum()
print(f"{amplify} amplification target(s) of {len(model.reactions)} reactions")
print(f"{len(result.targets)} rows in total, both directions")
print(f"enforced flux from {result.enforced[0]:.3f} to {result.enforced[-1]:.3f}")
```

```text
12 amplification target(s) of 53 reactions
38 rows in total, both directions
enforced flux from 0.180 to 1.800
```

`result.targets` holds every classified reaction, with a `target_type` column of `amplify`, `knockdown` or `knockout`, and `result.amplification` selects the amplification targets. Targets of equal score are listed in model order. `equality=True` fixes the flux at each level, as the GECKO function `ecFSEOF` does.

`fseof` returns the whole scan in addition to its conclusion. `scan` is the matrix of fluxes by reaction and enforced flux level, `enforced` holds the levels, and `targets` is the classified table per reaction, sorted by score. `gene_targets` aggregates the result to genes, which is the usual form of a strain-design list.

`min_target` sets the lower end of the enforced range, by default one step (the top of the scan divided by `n_steps`). Passing the flux of the target reaction at the growth optimum as `min_target` starts the scan at the level that the cell already has.
:::
::::

The scan runs for `iterations` (Python `n_steps`) steps, ten by default. The top of the scan is `coefficient` (Python `max_fraction`) times the theoretical maximum product flux, `0.9` by default. The enforced flux is a lower bound on the target reaction by default.

`corrThreshold` (Python `correlation_threshold`) determines what counts as a target. A reaction is kept when the absolute Pearson correlation between its flux and the enforced product flux is at least this value, `0.9` by default. Alternative optima make individual fluxes change erratically between steps, and the threshold removes the reactions whose flux is not close to linear in the enforced flux. A reaction whose flux changes by less than 1e-5 of its maximum is left out, because its flux is constant apart from the solver tolerance. The slope or the score ranks the targets that remain.

## Reading the scan

The reliability of a target depends on the trend behind it. The scan matrix, which `fseof` returns in Python, separates a reaction that rises steadily from a reaction that changes once and then stops changing.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
idx = find(targets.logical);
[~, order] = sort(round(abs(targets.slope(idx)), 3), 'descend');
for i = 1:min(5, numel(order))
    j = idx(order(i));
    fprintf('  %-10s slope %8.3f\n', model.rxns{j}, targets.slope(j));
end
```

```text
  ethOUT     slope    1.000
  ADH1       slope    1.000
  PDC        slope    0.864
  PYK        slope    0.503
  GPM        slope    0.467
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
print(result.targets.head(5).to_string())
```

```text
   reaction                    name subsystem             gene_reaction_rule                        genes target_type     slope  correlation  initial_flux  final_flux     score
0    ethOUT   Production of ethanol    [None]                                                          []     amplify  1.000000     1.000000      0.180000    1.799998  1.000000
1      ADH1   Alcohol dehydrogenase    [None]  YGL256W or YMR303C or YOL086C  [YGL256W, YMR303C, YOL086C]     amplify  1.000000     1.000000      0.180000    1.799998  1.000000
2       PDC  Pyruvate decarboxylase    [None]  YGR087C or YLR134W or YLR044C  [YGR087C, YLR044C, YLR134W]     amplify  0.864032     0.999817      0.452739    1.840190  0.863873
3      o2IN            Uptake of O2    [None]                                                          []   knockdown -0.680911    -0.980680      1.101854    0.049522  0.667756
4  ShuttleX          NAD(H) shuttle    [None]                                                          []   knockdown -0.659831    -0.999577      1.183608    0.120575  0.659551
```

The rows of `scan` show the flux at each enforced level:

```python
print(result.scan.loc[["PDC", "o2IN"]].round(3).to_string(header=False))
```

```text
PDC   0.453  0.609  0.765  0.920  1.076  1.232  1.409  1.553  1.696  1.84
o2IN  1.102  0.947  0.792  0.637  0.482  0.327  0.183  0.139  0.094  0.05
```

The flux through `PDC` rises at every level. The flux through `o2IN` falls by about 0.15 per level up to the seventh level and by about 0.04 per level after it.
:::
::::

:::{difference} MATLAB lists the amplification targets by slope and Python lists all targets by score
The Python table contains the knockdown targets `o2IN` and `ShuttleX`, which the MATLAB example leaves out. The score is the absolute slope times the absolute correlation.
:::

The slope is the change of the flux of a reaction per unit of enforced product. Its sign gives the direction of the change to apply, and its magnitude gives the strength. Neither shows that the change is achievable. FSEOF works on the stoichiometry and the bounds and has no information on regulation, enzyme capacity or toxicity.

## Reporter metabolites

Reporter metabolites start from expression data. Given the result of a differential-expression analysis, the reporter-metabolite method identifies the metabolites whose neighbourhood responds most strongly at the transcript level. The algorithm scores each metabolite from the p-values of the genes that catalyse its reactions and corrects for the number of these genes. A metabolite in a large subsystem does not rank high by size alone.

[`expression.txt`](../data/expression.txt) holds the p-values of 6084 yeast genes from a microarray experiment. It is the data file of the original RAVEN tutorials. Some genes have more than one line, and the example keeps the first, because the method takes one p-value per gene.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
expression = readtable('expression.txt', 'FileType', 'text', ...
    'Delimiter', '\t', 'ReadVariableNames', false);
[genes, first] = unique(expression.Var1, 'stable');
pvalues = expression.Var2(first);
fprintf('%d of %d model genes have a p-value\n', ...
    sum(ismember(model.genes, genes)), numel(model.genes));

repMets = reporterMetabolites(model, genes, pvalues);
for i = 1:5   % sorted by z-score, highest first
    fprintf('  %-8s z %6.3f  p %.4f  genes %d\n', repMets(1).mets{i}, ...
        repMets(1).metZScores(i), repMets(1).metPValues(i), ...
        repMets(1).metNGenes(i));
end
```

```text
60 of 61 model genes have a p-value
  F6P_c    z  1.610  p 0.0537  genes 7
  P6G_c    z  1.555  p 0.0600  genes 5
  E4P_c    z  1.427  p 0.0767  genes 3
  S7P_c    z  1.427  p 0.0767  genes 3
  ACCOA_c  z  1.277  p 0.1008  genes 3
```

`printResults` prints the top 20, and `outputFile` writes all metabolites to a file.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import pandas as pd

from raven_toolbox.analysis import reporter_metabolites

expression = pd.read_csv("expression.txt", sep="\t", names=["gene", "p"])
expression = expression.drop_duplicates("gene")
pvalues = dict(zip(expression.gene, expression.p))
found = sum(gene.id in pvalues for gene in model.genes)
print(f"{found} of {len(model.genes)} model genes have a p-value")

results = reporter_metabolites(model, pvalues)
print(results[0].table.head(5).to_string(index=False))
```

```text
60 of 61 model genes have a p-value
metabolite                              name  z_score  p_value  n_genes   mean_z    std_z
     F6P_c beta-D-fructofuranose 6-phosphate 1.609603 0.053742        7 1.599667 1.386285
     P6G_c             6-phospho-D-gluconate 1.554811 0.059996        5 1.710284 0.958900
     S7P_c         sedoheptulose 7-phosphate 1.427407 0.076731        3 1.874100 2.202158
     E4P_c           D-erythrose 4-phosphate 1.427407 0.076731        3 1.874100 2.202158
   ACCOA_c                        acetyl-CoA 1.277279 0.100752        3 1.763844 0.831307
```

`reporter_metabolites` returns one result per gene set. Without fold changes there is one result, `"all"`, and with `gene_fold_changes` there are three, with `"up"` and `"down"` for the two subsets. Each result has a `table` with the z-score, the p-value and the number of genes behind each metabolite.
:::
::::

The lowest p-value is above 0.05, so this experiment points to no metabolite of the small model. The first four are intermediates of the pentose phosphate pathway.

`geneFoldChanges` (Python `gene_fold_changes`) takes log fold changes, and a value of 0 or more counts as up-regulated. It adds two results next to the full test, one for the up-regulated and one for the down-regulated genes. Genes that the model does not have and missing (NaN) p-values are dropped. A p-value outside `[0, 1]` raises an error, because one invalid value would turn the whole result into `NaN`.

:::{admonition} Troubleshooting
:class: warning

- FSEOF is read as a prediction. It reports what the stoichiometry allows when product formation is forced, which is a hypothesis to test.
- The target list contains noise. With a lowered correlation threshold, alternative optima appear as targets. When the flux of a reaction is not close to linear in the enforced product, its slope has no meaning.
- A product that the model cannot make is forced. When the target exchange cannot carry flux, `FSEOF` in MATLAB enforces a flux of 0 at every step and finds no target, and `fseof` in Python raises `ValueError` before the scan. A single solve checks this first.
- The p-values of reporter metabolites are not corrected for multiple testing. In five runs with random gene p-values on yeast-GEM, 114 to 122 of 2473 metabolites had a p-value below 0.05. Check first that the differential-expression analysis has significant genes. Supply the p-values of all measured genes of the model, because the method uses them as the background.
:::

## See also

- [Simulating growth with FBA](fba.md): the solve that each FSEOF step performs.
- [Random sampling](sampling.md): the other way to ask what a network can do, which a single optimum does not show.
- [Deletions and essentiality](deletions.md): knockouts.
