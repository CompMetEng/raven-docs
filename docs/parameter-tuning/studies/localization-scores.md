# Compartment labels of localisation scores

`parseScores` (Python: the loaders `load_compartments`, `load_deeploc`, `load_mulocdeep` and `load_uniprot`) translates the compartment names of a predictor or database into the compartments of a model. `defaultCompartmentMap` (Python `DEFAULT_COMPARTMENT_MAP`) translates both "cytoplasm" and "cytosol" to `c`.

For scores from the integrated channel of the [COMPARTMENTS](https://compartments.jensenlab.org/) database, this map gives many genes two best compartments. The database scores "cytoplasm" for every protein inside the cell and outside the nucleus, so a mitochondrial protein has the highest score for both. A map without "cytoplasm" removes most of these ties. `defaultCompartmentMap('compartments')` (Python: `COMPARTMENTS_COMPARTMENT_MAP`) is this map.

| Species | Genes | Tied, default map (%) | Tied, without "cytoplasm" (%) | Macro F1, default map | Macro F1, without "cytoplasm" |
|---|---|---|---|---|---|
| Yeast | 3088 | 39 | 11 | 0.81 | 0.85 |
| Human | 7279 | 34 | 12 | 0.81 | 0.86 |
| Mouse | 4094 | 34 | 11 | 0.79 | 0.83 |
| *A. thaliana* | 4235 | 44 | 10 | 0.75 | 0.81 |

The right compartment is an experimental location in UniProt. The macro F1 is the mean over the compartments. The map was chosen on yeast and human and then tested on mouse and *A. thaliana*.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
GSS = parseScores('yeast_compartment_integrated_full.tsv', ...
    'predictor', 'compartments', 'compartmentMap', defaultCompartmentMap('compartments'));
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.localization.scores import COMPARTMENTS_COMPARTMENT_MAP, load_compartments

scores = load_compartments("yeast_compartment_integrated_full.tsv",
                           compartment_map=COMPARTMENTS_COMPARTMENT_MAP)
```
:::
::::

## Other sources

- The channel with sequence-based predictions of COMPARTMENTS had fewer ties without "cytoplasm" too, and a higher macro F1 (0.32 to 0.37 in yeast).
- In the text-mining channel the terms are not tied, and the map without "cytoplasm" lowered the macro F1. `defaultCompartmentMap` (Python `DEFAULT_COMPARTMENT_MAP`) suits this channel.
- In UniProt, "Cytoplasm" is the usual name for the cytosol. `defaultCompartmentMap` (Python `DEFAULT_COMPARTMENT_MAP`) suits it.

## Limits

The integrated channel contains annotations of UniProt, so the reference is not independent of it. The difference between the two maps has the same direction in the prediction channel. Whether that channel uses UniProt was not checked.

The maps in the test also had "chloroplast" and "plastid", which `defaultCompartmentMap` (Python `DEFAULT_COMPARTMENT_MAP`) has not. The map is written for yeast and fungal models, so another organism needs its own compartments in the map.

## Set-up

The files of COMPARTMENTS and the UniProt entries were downloaded in December 2026. A gene is counted when it has a score and an experimental location. The scripts are in [`scripts/parameter_tuning/localization/`](https://github.com/CompMetEng/raven-docs/tree/develop/scripts/parameter_tuning/localization).
