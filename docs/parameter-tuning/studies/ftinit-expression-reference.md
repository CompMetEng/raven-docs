# Expression reference in ftINIT

ftINIT scores each gene by its expression relative to a reference: `5·ln(level/reference)`, limited to values from -5 to 10. Reactions with a positive score are kept and reactions with a negative score are removed where the network allows it. The field `threshold` of `transcrData` (Python: the argument `threshold` of `TranscrData`) sets the reference.

The default threshold is 1, for levels in transcripts per million (TPM). The reference is then the same for all genes, and a model depends on its own sample. The default of RAVEN 2 was the mean of each gene over the samples in the table. With that reference, a model depends on the other samples, and a gene with the same level in all samples has a score near 0. The mean has to be given explicitly:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
transcrData.threshold = mean(transcrData.levels, 2, 'omitnan');
model = ftINIT(prepData, 'liver', [], [], transcrData);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
data = TranscrData(genes, tissues, celltypes, levels, threshold=np.nanmean(levels, axis=1))
model = ftinit(prep, tissue="liver", transcr=data)
```
:::
::::

The mean over the samples is the approach of the original tINIT, and `getINITModel` still uses it when no threshold is given. For ftINIT, 1 TPM has been the standard: the [code of its publication](https://github.com/SysBioChalmers/SingleCellModeling) and the [Human-GEM guide](https://sysbiochalmers.github.io/Human-GEM-guide/gem_extraction/) use it. The threshold has the unit of the data, so the default suits TPM values without a logarithm, and other data need another threshold.

## Effect on the model

```{image} ../../_static/parameter-tuning/ftinit-options-light.svg
:class: only-light
:alt: Reactions that change with each option of ftINIT, compared with another seed and another cell line
```
```{image} ../../_static/parameter-tuning/ftinit-options-dark.svg
:class: only-dark
:alt: Reactions that change with each option of ftINIT, compared with another seed and another cell line
```

The figure has the number of reactions that differ from the model of the same cell line with the mean as the reference, as the median and the range over five cell lines, on a logarithmic axis. The first and the last row give the scale: two builds with different seeds, and two cell lines.

- A threshold changed 1950 to 3056 reactions, about as many as another cell line. A model had 5585 reactions with the mean of the samples and 7283 with 1 TPM, as the mean of the five lines.
- Removing two or three of the five samples from the table changed 610 to 1969 reactions of a model with the mean. With a threshold, the other samples have no effect.
- The score of reactions without genes (`noGeneScore`), the step series `2+1` and noise of 5 % on the expression changed between 79 and 372 reactions.

`noGeneScore` can be set in raven-toolbox and not in `ftINIT` of RAVEN.

## Comparison with gene essentiality

Models of 24 cancer cell lines, each from another tissue, were compared with the CRISPR screens of the same lines. A gene is predicted as essential when one of the essential metabolic tasks fails without it.

| Reference | Matthews correlation | Difference from the mean (95 % interval) | Lines with a higher value |
|---|---|---|---|
| Mean of the samples (RAVEN 2) | 0.301 | | |
| 1 TPM (default) | 0.330 | 0.029 (0.024 to 0.036) | 23 of 24 |
| 5 TPM | 0.328 | 0.028 (0.023 to 0.033) | 24 of 24 |
| 25th percentile of the sample | 0.330 | 0.029 (0.023 to 0.036) | 23 of 24 |
| 1 TPM, scores shuffled between genes | 0.317 | | |

:::{admonition} Weight of this evidence
:class: note

Models from shuffled scores had nearly the same correlation: real data were better by 0.013 (0.009 to 0.017) at 1 TPM. Shuffled scores at 1 TPM had a higher correlation than real data with the mean as the reference. The difference between the references comes mostly from the size of the model. Gene essentiality shows whether a setting removes too many reactions. It does not show that a model fits its tissue.
:::

The three thresholds had equal correlations, so the data do not select a value. The default of 1 TPM is a convention.

## Choice of the reference

- The default suits models that are built from TPM values one by one, at different times or from few samples.
- The mean of the samples suits a question about differences between samples. The same table is then needed for each model, and it has to be reported with the result.

## Limits

- All models use the template Human-GEM.
- The threshold values were tested on RNA-seq data in TPM. Microarray data and logarithmic values need another reference.
- Replicates of one sample were not tested.

## Set-up

Human-GEM 2.2.0 with its essential tasks, series `1+1`, `resolve_ties=True`, `prove_abs_gap=1.0` and a time limit of 900 s per solve, in raven-toolbox `ccddaa5` with Gurobi. The option comparison used the five cell lines of Hart et al. 2015 that belong to the tests of Human-GEM. The 24 cell lines are one random line from each of the 24 largest tissue lineages of [DepMap 24Q4](https://doi.org/10.25452/figshare.plus.27993248), without the lines of Hart et al.; a gene is essential at a dependency probability above 0.5. `scoreModel` of RAVEN uses the same formula. The scripts are in [`scripts/parameter_tuning/init/`](https://github.com/CompMetEng/raven-docs/tree/develop/scripts/parameter_tuning/init).
