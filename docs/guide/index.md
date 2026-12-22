# Guide

Each page of the guide covers one task, with MATLAB and Python examples side by side. The pages can be read in the order below or one at a time; [Getting started](getting-started.md) is the first. [Functions from cobrapy](cobrapy.md) explains the badge on functions that come from cobrapy, and [Executed examples](executed-examples.md) describes how the examples are checked.

## Pages

### Foundations

1. [Getting started](getting-started.md): load a model and inspect it.
2. [Model structure and identifiers](model-structure.md): how the RAVEN struct and `cobra.Model` correspond, field by field.
3. [Reading and writing models](io.md): SBML, RAVEN YAML, Excel and text, and the layout of a model repository.

### Simulation

4. [Simulating growth with FBA](fba.md): objective, bounds, solving and reading the fluxes.
5. [Growth media and conditions](media.md): defining a medium and keeping a condition as data.
6. [Solvers and configuration](solvers.md): selecting a solver and reading what it returns.
7. [Comparing a model with measured conditions](experiments.md): measured growth rates and fluxes, one condition applied to a model, and the distance between a simulation and the data.

### Building and curating

8. [Building a model from scratch](building.md): metabolites, reactions, genes and exchange reactions.
9. [Editing an existing model](editing.md): stoichiometry, gene-reaction rules, bounds and deletions.
10. [Quality control](quality-control.md): structure, mass balance, blocked reactions and mass produced from nothing.
11. [Table-driven curation](curation.md): curation kept as reviewable tables.
12. [Biomass composition and annotation](biomass.md): the composition of the biomass reaction, rescaling it, and the annotation that the model keeps after the solve.
13. [Pooled and SLIME lipid models](lipids.md): the two formulations of lipid metabolism, converting between them, and the lipid config.

### Reconstruction

14. [Reconstruction from homology](homology.md): aligning a proteome against the genes of a template model, and the effect of the cut-offs.
15. [Reconstruction from KEGG](kegg.md): a draft without a template model, and what such a draft lacks.
16. [Context-specific models with ftINIT](init.md): integrating omics data and extracting a cell-line model from Human-GEM and RNA-seq data.

### Analysis and repair

17. [Metabolic tasks](tasks.md): defining what a model must be able to do and checking that it keeps that ability.
18. [Deletions and essentiality](deletions.md): knockouts, essential genes and reactions, and MOMA.
19. [Gap-filling](gap-filling.md): closing the gaps of a draft model.
20. [Flux variability and alternative optima](fva.md): the range of each flux and the predictions that the model fixes.
21. [Random sampling](sampling.md): the flux distribution behind those ranges, its conditioning on a state, and the choice of a sampling method.
22. [Comparing sampling methods](sampling-methods.md): effective sample size per core-second, split R-hat and agreement of three sampling methods on four models, and the model types they suit.

### Comparing and engineering

23. [Combining and simplifying models](combining.md): merging models on metabolite names and taking a model apart.
24. [Comparing models](comparing.md): the differences between two models and their effect on predictions.
25. [Engineering targets](engineering.md): FSEOF for over-production targets and reporter metabolites for the metabolites around a transcriptional response.

## Example data

| File | Content |
|---|---|
| [`smallYeast.yml`](../data/smallYeast.yml) | Central carbon metabolism of yeast; the default example |
| [`smallYeastBad.yml`](../data/smallYeastBad.yml) | The same model with deliberate errors, used on the curation pages |
| [`empty.xml`](../data/empty.xml) | A starter model with four metabolites and one reaction, the start of a model built from scratch |
| [`yeast-GEM.yml`](../data/yeast-GEM.yml) | yeast-GEM v9.1.0, the consensus *S. cerevisiae* model, for pages that need a genome-scale model |
| [`yeast-GEM.xml`](../data/yeast-GEM.xml) | yeast-GEM v9.1.0 as SBML |
| [`anaerobic.yml`](../data/anaerobic.yml) | A condition file: yeast-GEM under anaerobic conditions |
| [`fluxData.tsv`](../data/fluxData.tsv) | Three conditions with a growth rate and exchange fluxes for yeast-GEM, in the format for measured data; the values are not measurements |
| [`zeroFlux.tsv`](../data/zeroFlux.tsv) | The reactions that carry no flux in those conditions |

## Protocol and legacy tutorials

| Resource | Content |
|---|---|
| [GEM reconstruction protocol, *H. polymorpha*](../protocol/index.md) | Homology-based reconstruction of `hanpo-GEM`, from the template models to a draft that grows on methanol. MATLAB; not executed. |
| [Legacy tutorials](../tutorials/index.md) | Five exercises from the original RAVEN paper (Agren et al., 2013), adapted to run with current RAVEN and otherwise unchanged. MATLAB. |

The task pages are for looking up a single task. The protocol follows one reconstruction in order.

```{toctree}
:hidden:
:caption: Foundations

getting-started
model-structure
io
```

```{toctree}
:hidden:
:caption: Simulation

fba
media
solvers
experiments
```

```{toctree}
:hidden:
:caption: Building and curating

building
editing
quality-control
curation
biomass
lipids
```

```{toctree}
:hidden:
:caption: Reconstruction

homology
kegg
init
```

```{toctree}
:hidden:
:caption: Analysis and repair

tasks
deletions
gap-filling
fva
sampling
sampling-methods
```

```{toctree}
:hidden:
:caption: Comparing and engineering

combining
comparing
engineering
```

```{toctree}
:hidden:
:caption: Data and examples

../data/README
executed-examples
cobrapy
```

```{toctree}
:hidden:
:caption: Protocol and tutorials

../protocol/index
../tutorials/index
```
