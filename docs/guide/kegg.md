<!-- run-examples: skip-file -->

# Reconstruction from KEGG

[Reconstruction from homology](homology.md) needs a template model of a related organism. KEGG needs none, because its orthology groups (KOs) are linked to reactions, and annotating a genome with KOs gives a draft directly. The method depends on whether the organism is in KEGG.

The documentation build does not run these examples. A KEGG reconstruction downloads tens of megabytes and takes minutes. The Python numbers come from raven-toolbox 3.0.0b2 with the `kegg120` artefacts.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `getKEGGModelForOrganism` | `get_kegg_model_for_organism_from_artefacts` | draft from the KEGG annotation of an organism |
| `getKEGGModelForOrganism` (with `fastaFile`) | `get_kegg_model_from_sequences_with_artefacts` | draft from an HMM search of the query proteins |
| `getModelFromKEGG` | `build_reference_model` | the KEGG reference model; MATLAB loads it with its genes and caches it, and Python builds it without genes from the parsed files of a KEGG release |

## Organisms in KEGG

When KEGG has the species (`sce` for *S. cerevisiae*), the assignments of genes to KOs exist and no sequence search is needed. This method is faster, and it applies when the organism is in KEGG. It does not fetch the HMM library.

The artefacts (a reference model without genes and the tables of KOs, reactions and organism genes, about 51 MB) are fetched from the `kegg120` release of `toolbox-assets` on first use and cached. [Download data and binaries](../installation/data-and-binaries.md) gives the location and describes how to fetch them before a batch run.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = getKEGGModelForOrganism('sce');
```

The first call assembles the global KEGG model with `getModelFromKEGG` and saves it as `keggModel.mat`. The file needs a few hundred MB of disk.

This method does not read `dataDir`, `cutOff`, `minScoreRatioKO`, `minScoreRatioG` and `outDir`, which apply to a sequence search. The settings `keepSpontaneous`, `keepUndefinedStoich`, `keepIncomplete` and `keepGeneral` apply.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.reconstruction.kegg import (
    get_kegg_model_for_organism_from_artefacts,
)

model = get_kegg_model_for_organism_from_artefacts("sce")
print(f"{len(model.reactions)} rxns, {len(model.metabolites)} mets, "
      f"{len(model.genes)} genes")
```

```text
1362 rxns, 1507 mets, 837 genes
```
:::
::::

:::{difference} MATLAB caches the assembled KEGG model and Python assembles the draft in every run
In MATLAB, the first build takes a while, and later calls load the cached file. In Python, the first run takes a few minutes, and later runs take about as long, because assembling the draft from the tables is slow and the download is not.
:::

## Organisms absent from KEGG

For an organism that is not in KEGG, the KO assignments are made from sequence. Both toolboxes search the proteins of the organism against a library of profile HMMs, one per KO, trained on prokaryotic or on eukaryotic sequences.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = getKEGGModelForOrganism('hpo', ...
    'fastaFile', 'hanpo.faa', ...
    'dataDir', fullfile(tempdir, 'kegg120_eukaryotes'), ...
    'outDir', fullfile(tempdir, 'hanpo_hmm'));
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.reconstruction.kegg import (
    get_kegg_model_from_sequences_with_artefacts,
)

hanpo_model = get_kegg_model_from_sequences_with_artefacts("hanpo.faa", domain="eukaryotes")
```
:::
::::

The eukaryotic HMM library is 140 MB compressed and is downloaded on first use. A search of the proteome of *S. cerevisiae* (6021 sequences) against it takes about 1.5 minutes on 4 to 16 threads. The search uses `hmmsearch` of HMMER, which both toolboxes download when it is missing ([Download data and binaries](../installation/data-and-binaries.md)). In Python, `run_hmmsearch` and `get_kegg_model_from_sequences` use every CPU that the process can run on when `threads` is not given. In MATLAB, `getKEGGModelForOrganism` runs `hmmsearch` on the cores assigned to MATLAB (`feature('numcores')`) and has no option for the number of threads.

Three cut-offs decide which genes are assigned to a KO. `cutOff` (Python `cutoff`, default 1e-30) is the largest E-value of a hit. `minScoreRatioKO` (Python `min_score_ratio_ko`, default 0.3) removes genes that fit a KO much worse than the best gene of that KO. `minScoreRatioG` (Python `min_score_ratio_g`, default 1.0) removes KOs that fit a gene worse than its best KO, so a gene keeps its best KO. With these defaults, a draft held 97 % of the reactions of the KEGG annotation in 222 organisms, and 83 % of its reactions were in that annotation ([KEGG HMM cut-off calibration](../parameter-tuning/studies/kegg-hmm-cutoff-calibration.md)). RAVEN 2 used 1e-50 and 0.8 for the first and the third.

## Contents of a KEGG draft

A KEGG draft has the size of a genome-scale model. It cannot be simulated before exchange reactions, a biomass reaction and compartments are added. The draft of `sce` that raven-toolbox makes has this content:

```text title="the sce draft"
reactions:     1362
metabolites:   1507
genes:          837
compartments:  1 (everything is in 's')
exchange rxns:   0
objective:       none
```

The draft has one compartment. KEGG describes reactions, so every metabolite is in one undifferentiated space. A KEGG draft cannot distinguish mitochondrial and cytosolic reactions until it is localised. `predictLocalization` and `assignCompartments` (Python `predict_localization` and `assign_compartments`) assign the reactions to compartments from localisation scores. The scores need a map of compartment names that suits their source ([Compartment labels of localisation scores](../parameter-tuning/studies/localization-scores.md)). [Combining and simplifying models](combining.md) covers the reverse operation and what it discards.

The genes of a reaction are joined with `or` in every rule. KEGG does not state which genes form a complex, so the subunits of a complex appear as isozymes. Correct these rules before predicting gene deletions.

The flags determine how inclusive the draft is. `keepIncomplete` (Python `keep_incomplete`) keeps reactions that KEGG labels incomplete, erroneous or unclear. Of these reactions, 64 % are not balanced ([KEGG HMM cut-off calibration](../parameter-tuning/studies/kegg-hmm-cutoff-calibration.md#labels-of-kegg-reactions)), so the flag is turned off before flux calculations. `keepUndefinedStoich` (Python `keep_undefined_stoich`) keeps reactions with `n` or `x` in the stoichiometry, which cannot be balanced as written.

:::{python} In MATLAB, the options `'keepIncomplete', false` and `'keepUndefinedStoich', false` of `getKEGGModelForOrganism` turn them off.
With both turned off:

```python
strict = get_kegg_model_for_organism_from_artefacts(
    "sce", keep_incomplete=False, keep_undefined_stoich=False)
print(f"{len(strict.reactions)} rxns, {len(strict.genes)} genes "
      f"(from {len(model.reactions)} and {len(model.genes)})")
```

```text
1353 rxns, 826 genes (from 1362 and 837)
```
:::

Turning both flags off removes nine reactions from the draft of `sce`, and the effect differs between organisms and should be measured for each. `keepGeneral` (Python `keep_general`) is off by default, unlike the other flags. General reactions are placeholders such as "an alcohol + NAD+", and admitting them produces a network that appears to do more than it can.

:::{admonition} Troubleshooting
:class: warning

- The KO assignment is trusted. A KO is an orthology group, which does not demonstrate an activity in the organism, and a partial HMM hit is weaker.
- The stoichiometry is undefined. Reactions with `n` or `x` coefficients cannot be mass-balanced. They are kept by default because removing them removes real chemistry, and they affect [Quality control](quality-control.md).
- The KEGG release changes. The artefacts are built from one KEGG release, `kegg120` here. A rebuild with another release gives a different model, so record the release.
:::

## See also

- [Reconstruction from homology](homology.md): the same goal with a template model in place of an orthology database.
- [Reconstruct a model for a new organism](reconstruction.md): the steps that follow a draft.
- [Gap-filling](gap-filling.md): the step after the exchange reactions, the biomass reaction and the compartments are added.
