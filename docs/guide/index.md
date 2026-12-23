# Guide

Each page of the guide covers one task, with MATLAB and Python examples side by side. The pages can be read in the order below or one at a time; [What is a genome-scale model?](genome-scale-models.md) is the first, and a reader who knows these models starts at [Getting started](getting-started.md). [About the examples](#about-the-examples) describes how the examples are checked and explains the badge on functions that come from cobrapy.

## Pages

### Foundations

1. [What is a genome-scale model?](genome-scale-models.md): the parts of a model and a first growth rate.
2. [Getting started](getting-started.md): load a model and inspect it.
3. [Model structure and identifiers](model-structure.md): how the RAVEN struct and `cobra.Model` correspond, field by field.
4. [Reading and writing models](io.md): SBML, RAVEN YAML, Excel and text, and the layout of a model repository.

### Simulation

5. [Simulating growth with FBA](fba.md): objective, bounds, solving, reading the fluxes and comparing two solutions.
6. [Growth media and conditions](media.md): defining a medium and keeping a condition as data.
7. [Solvers and configuration](solvers.md): selecting a solver and reading what it returns.
8. [Comparing a model with measured conditions](experiments.md): measured growth rates and fluxes, one condition applied to a model, and the distance between a simulation and the data.

### Building and curating

9. [Building a model from scratch](building.md): metabolites, reactions, genes, exchange reactions and compartments.
10. [Editing an existing model](editing.md): stoichiometry, gene-reaction rules, renaming, merging, bounds and deletions.
11. [Quality control](quality-control.md): structure, mass balance, blocked reactions, mass produced from nothing, duplicate reactions and gene rules.
12. [Table-driven curation](curation.md): curation kept as reviewable tables.
13. [Biomass composition](biomass.md): the composition of the biomass reaction, changing one component of it, and the ATP cost of maintenance.
14. [Annotation](annotation.md): SBO terms, cross-references, free energies, SMILES and protein mass.
15. [Pooled and SLIME lipid models](lipids.md): the two formulations of lipid metabolism, converting between them, and the lipid config.

### Reconstruction

16. [Protein sequences and gene identifiers](protein-sequences.md): downloading a proteome and giving its genes the identifiers of the model.
17. [Reconstruct a model for a new organism](reconstruction.md): the steps from protein sequences to a saved model that grows, run once on a small network.
18. [Reconstruction from homology](homology.md): aligning a proteome against the genes of a template model, and the effect of the cut-offs.
19. [Reconstruction from KEGG](kegg.md): a draft without a template model, and what such a draft lacks.
20. [Context-specific models with ftINIT](init.md): integrating omics data and extracting a cell-line model from Human-GEM and RNA-seq data.
21. [A published reconstruction: *Hansenula polymorpha*](../protocol/index.md): what a genome-scale reconstruction from two templates needs in addition. MATLAB; not executed.

### Analysis and repair

22. [Metabolic tasks](tasks.md): defining what a model must be able to do and checking that it keeps that ability.
23. [Deletions and essentiality](deletions.md): knockouts, essential genes and reactions, and MOMA.
24. [Gap-filling](gap-filling.md): closing the gaps of a draft model.
25. [Flux variability and alternative optima](fva.md): the range of each flux at the optimum, and which fluxes the model determines uniquely.
26. [Random sampling](sampling.md): the flux distribution behind those ranges, its conditioning on a state, and the choice of a sampling method.
27. [Comparing sampling methods](sampling-methods.md): effective sample size per core-second, split R-hat and agreement of three sampling methods on four models, and the model types they suit.
28. [Following a flux through the network](following-fluxes.md): the path between two reactions and the neighbours of a reaction in an FBA solution.

### Comparing and engineering

29. [Combining and simplifying models](combining.md): merging models on metabolite names and taking a model apart.
30. [Comparing models](comparing.md): the differences between two models and their effect on predictions.
31. [Engineering targets](engineering.md): production at each growth rate, FSEOF for over-production targets and reporter metabolites for the metabolites around a transcriptional response.

## About the examples

The files that the examples load are listed in [Example data](../data/README.md). The scripts of the original RAVEN tutorials (MATLAB) are in the folder [`tutorials/`](https://github.com/CompMetEng/RAVEN/tree/develop/tutorials) of the RAVEN repository.

(executed-examples)=
A workflow runs the code on the task pages every week and after each change, with the latest development versions of RAVEN and raven-toolbox, MATLAB and Python separately ([Guide examples](https://github.com/CompMetEng/raven-docs/actions/workflows/examples.yml)). A run fails when a block raises an error or prints another output than the page. The blocks of a page run in order in one session, so a block uses what the preceding blocks made, and a page is read from its Setup section.

Three pages and part of another are not executed. [Protein sequences and gene identifiers](protein-sequences.md) downloads a genome from NCBI. [Reconstruction from KEGG](kegg.md) downloads tens of megabytes and takes minutes, and the Human-GEM steps of [Context-specific models with ftINIT](init.md) take hours. These pages quote the run that their numbers come from. [A published reconstruction](../protocol/index.md) takes hours and prints no output. A few further blocks are marked as not run on their own page, with the reason.

(cobrapy)=
In the Python part of a page, a function that comes from cobrapy has a {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` badge that links to the cobrapy documentation, and its import line shows where it lives (`from cobra.io import read_sbml_model`). The page [Find a function](../find-a-function.md) lists the functions of cobrapy that replace a RAVEN function.

```{toctree}
:hidden:
:caption: Foundations

genome-scale-models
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
annotation
lipids
```

```{toctree}
:hidden:
:caption: Reconstruction

protein-sequences
reconstruction
homology
kegg
init
../protocol/index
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
following-fluxes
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
:caption: Data

../data/README
```
