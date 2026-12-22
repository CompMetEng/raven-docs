# GEM reconstruction protocol: *Hansenula polymorpha*

The protocol is a complete homology-based reconstruction of `hanpo-GEM`, from the template models as input to a draft that grows on methanol. It follows the published pipeline in order and states the choices that were made. The published protocol is:

> Zorrilla F, Kerkhoven EJ (2022). *Reconstruction of Genome-Scale Metabolic Model for* Hansenula polymorpha *Using RAVEN.* In: *Yeast Metabolic Engineering: Methods and Protocols*, Methods in Molecular Biology vol. 2513, pp. 271–290. <https://doi.org/10.1007/978-1-0716-2399-2_16>

All scripts and data are in the [hanpo-GEM](https://github.com/SysBioChalmers/hanpo-GEM) repository, where `hanpo-GEM` is the short name of the model. [`code/reconstructionProtocol.m`](https://github.com/SysBioChalmers/hanpo-GEM/blob/main/code/reconstructionProtocol.m) holds the complete, runnable version of every command on these pages. Its sections 3.1 to 3.9 correspond to the pages in the order of the steps below, and sections 3.7 and 3.8 correspond to the page Saving to GitHub and simulating. The commands on these pages leave out file locations, the parsing of the input files and a clean-up of the model before it is saved. Use the script to repeat the reconstruction.

The published protocol was written for RAVEN 2. The commands on these pages differ in minor details from the published version, to match RAVEN 3.

[Reconstruct a model for a new organism](../guide/reconstruction.md) gives the same steps in both languages on a small network, with every example executed. [What is a genome-scale model?](../guide/genome-scale-models.md) explains the terms. The protocol complements the [user guide](../guide/index.md). Each page of the guide covers one operation, and the protocol covers a whole reconstruction in order.

The guide covers MATLAB and Python, and the protocol steps use MATLAB. The documentation build does not run its commands, unlike the guide pages. Several steps take hours and need data that this site does not include.

## Template models

The protocol reconstructs a draft model for the methylotrophic yeast *Hansenula polymorpha* (also named *Ogataea polymorpha*). Two curated yeast models are the templates:

| Template | Organism | Role |
|---|---|---|
| [yeast-GEM](https://github.com/SysBioChalmers/yeast-GEM) | *Saccharomyces cerevisiae* (ascomycete) | primary template |
| [rhto-GEM](https://github.com/SysBioChalmers/rhto-GEM) | *Rhodotorula toruloides* (basidiomycete) | complementary template |

:::{admonition} Same identifier namespace
:class: warning

Multiple template models must use the same identifiers for metabolites, reactions and compartments. The yeast-GEM and rhto-GEM models used here share the identifier style.
:::

## Protocol steps

| Page | Content |
|---|---|
| [Materials and installation](materials.md) | software, databases and input files |
| [Importing template models](template-models.md) | the *S. cerevisiae* and *R. toruloides* models that the draft is built from |
| [Draft from homology](homology.md) | BLAST and `getModelFromHomology` ([Reconstruction from homology](../guide/homology.md)) |
| [Biomass composition](biomass.md) | measuring and assembling the biomass equation |
| [Curation of lipid reactions](lipid-curation.md) | the SLIME formalism for the lipid reactions |
| [Gap-filling](gap-filling.md) | making the draft able to produce biomass ([Gap-filling](../guide/gap-filling.md)) |
| [Saving to GitHub and simulating](simulation.md) | writing the model and checking that it grows |
| [Manual curation](manual-curation.md) | correcting gene associations and adding methanol metabolism |

## Related

- [Legacy tutorials](../tutorials/index.md): five shorter exercises from the original RAVEN paper.
- [Reconstruction from homology](../guide/homology.md): the same technique at small scale, in both languages, with every example executed.

```{toctree}
:hidden:

materials
template-models
homology
biomass
lipid-curation
gap-filling
simulation
manual-curation
```
