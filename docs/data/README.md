# Example data

The pages of the [user guide](../guide/index.md) load these files with a short path such as `smallYeast.yml`, which works for a reader who downloads the file.

| File | Size | Source | Used by |
|---|---|---|---|
| [`smallYeast.yml`](smallYeast.yml) | 44 kB | `RAVEN/tutorials/data/models/smallYeast.yml` | the default example model of most guide pages |
| [`empty.xml`](empty.xml) | 4 kB | `RAVEN/tutorials/data/empty.xml` | [Building a model from scratch](../guide/building.md): a starter model with four metabolites and one reaction |
| [`smallYeastBad.yml`](smallYeastBad.yml) | 44 kB | `RAVEN/tutorials/data/models/smallYeastBad.yml` | [Quality control](../guide/quality-control.md) and [Comparing models](../guide/comparing.md), which need a model with known errors |
| [`yeast-GEM.yml`](yeast-GEM.yml) | 3.6 MB | yeast-GEM v9.1.0, `model/yeast-GEM.yml` | the pages that need a genome-scale model: [Reading and writing models](../guide/io.md), [Simulating growth with FBA](../guide/fba.md), [Growth media and conditions](../guide/media.md), [Comparing a model with measured conditions](../guide/experiments.md), [Biomass composition](../guide/biomass.md) and [Pooled and SLIME lipid models](../guide/lipids.md) |
| [`yeast-GEM.xml`](yeast-GEM.xml) | 11.6 MB | yeast-GEM v9.1.0, `model/yeast-GEM.xml` | the same model as SBML, for [Reading and writing models](../guide/io.md) |
| [`lipid-profile.yml`](lipid-profile.yml) | 1 kB | the `lipid_conversion:` section of the lipid config of yeast-GEM (SLIMEr) | [Pooled and SLIME lipid models](../guide/lipids.md): the names that `unslimer` looks for in the SLIME model |
| [`anaerobic.yml`](anaerobic.yml) | 2 kB | transcribed from `anaerobicModel.m` of yeast-GEM | [Growth media and conditions](../guide/media.md) and [Comparing a model with measured conditions](../guide/experiments.md): a condition file, yeast-GEM under anaerobic conditions |
| [`fluxData.tsv`](fluxData.tsv) | 0.3 kB | written for this guide; the values are not measurements | [Comparing a model with measured conditions](../guide/experiments.md) |
| [`zeroFlux.tsv`](zeroFlux.tsv) | 0.02 kB | written for this guide | [Comparing a model with measured conditions](../guide/experiments.md) |
| [`expression.txt`](expression.txt) | 126 kB | `RAVEN/tutorials/data/omics/expression.txt` | [Engineering targets](../guide/engineering.md): p-values of yeast genes from a microarray experiment. The file does not name the experiment |
| [`tasks.txt`](tasks.txt) | 0.3 kB | written for this guide | [Metabolic tasks](../guide/tasks.md) and [Gap-filling](../guide/gap-filling.md): a task list for `smallYeast.yml` |
| [`curation-mets.tsv`](curation-mets.tsv) | 0.3 kB | written for this guide | [Table-driven curation](../guide/curation.md): a metabolite curation table |
| [`curation-genes.tsv`](curation-genes.tsv), [`curation-rxns.tsv`](curation-rxns.tsv), [`curation-rxns-coeffs.tsv`](curation-rxns-coeffs.tsv) | 0.3 kB together | written for this guide | [Table-driven curation](../guide/curation.md): the tables that add a gene and a reaction |
| [`hpa-sample.tsv`](hpa-sample.tsv) | 0.6 kB | an excerpt of ten rows in Human Protein Atlas format | [Context-specific models with ftINIT](../guide/init.md) |

The two small yeast models are part of the RAVEN Toolbox (GPL-3.0 licence). yeast-GEM is the consensus genome-scale model of *Saccharomyces cerevisiae* ([SysBioChalmers/yeast-GEM](https://github.com/SysBioChalmers/yeast-GEM), CC-BY-4.0). It is pinned at release v9.1.0, so the numbers printed in the guide stay reproducible while the model develops.

The `.yml` files are RAVEN YAML, read by `readYAMLmodel` in MATLAB and `read_yaml_model` in Python. `yeast-GEM.xml` is SBML, read by `importModel` and by `read_sbml_model` of cobrapy.

## Proteomes for homology reconstruction

`hanpo.faa` and `sce-template.faa` serve [Reconstruction from homology](../guide/homology.md) and [Reconstruct a model for a new organism](../guide/reconstruction.md).

| File | Content |
|---|---|
| [`hanpo.faa`](hanpo.faa) | the *Hansenula polymorpha* proteome with 5177 sequences, copied unchanged from the `hanpo-GEM` submodule (`data/genomes/hanpo.faa`) |
| [`sce-template.faa`](sce-template.faa) | 61 *S. cerevisiae* sequences (the genes of `smallYeast.yml`), extracted from `data/genomes/sce.faa` of the same submodule |
