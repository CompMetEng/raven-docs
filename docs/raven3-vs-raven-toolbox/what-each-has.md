# Features specific to each implementation

Some features belong to raven-toolbox alone, and some belong to RAVEN alone. The sections below describe both groups.

## Features specific to raven-toolbox

### Model type

A raven-toolbox model is a `cobra.Model`. Every function of cobrapy and of cobrapy-based packages applies to it without conversion. RAVEN uses a MATLAB struct as the model.

cobrapy provides flux balance analysis (FBA), flux variability analysis (FVA), knockouts and media handling. For the functions of RAVEN that cobrapy covers, the page [MATLAB vs Python](../matlab-vs-python.md) gives a cobrapy entry (see [Name differences](../raven3-vs-raven-toolbox.md#name-differences)). The function `setExchangeBounds` has two rows in the mapping: `set_exchange_bounds` in raven-toolbox and `cobra.Model.medium` in cobrapy.

### KEGG artefact generation

raven-toolbox builds the KEGG reference artefacts. It parses a KEGG release into tables of reactions and compounds, assembles the reference model with `build_reference_model`, builds the FASTA sets and HMM libraries per KEGG Orthology (KO) entry, and derives the phylogenetic distance matrix. The download of a KEGG release requires a KEGG FTP subscription, and the artefacts can be rebuilt from a specified KEGG release.

RAVEN loads published artefacts and does not produce them. The function `buildGlobalKEGGModel` joins a downloaded bundle onto the reference model, and the phylogenetic distance matrix is a file included with RAVEN (`keggPhylDist.mat`). In the mapping, `getModelFromKEGG` corresponds to `build_reference_model`, which loads in RAVEN and builds in raven-toolbox.

### Checksum registry for binaries and data

Both toolboxes check downloads against a published checksum.

### Further functions

Further features of raven-toolbox have no RAVEN counterpart in the generated mapping. Examples are `localization.relocate_reactions`, which places reactions in compartments chosen by a curator and repairs the model around that decision; `localization.triage_localization`; and the per-reaction confidence record of the `confidence` module, which scores the facets localization, equation and gene association and stores the scores in the reaction notes.

## Features specific to RAVEN

### Legacy tINIT method

The functions `getINITModel` and `runINIT` are the legacy tINIT method, which ftINIT replaces. RAVEN keeps them for models built with them. raven-toolbox implements ftINIT as its sole INIT variant, as a design decision. A model built with tINIT has to be reproduced in MATLAB (see [Context-specific models with ftINIT](../guide/init.md)).

### COBRA Toolbox conversion

The function `ravenCobraWrapper` converts a model in memory between the RAVEN structure and the COBRA Toolbox structure, and a round trip drops some fields. The model of raven-toolbox is a `cobra.Model`, so no in-memory conversion is needed and no equivalent exists. [Choosing an implementation](../raven3-vs-raven-toolbox.md#choosing-an-implementation) describes the exchange by file, and cobrapy writes the COBRA layout.

### Dynamic FBA

`runDynamicFBA` has no raven-toolbox counterpart by design. Python packages cover dynamic FBA, for example [dfba](https://pypi.org/project/dfba/) and [mewpy](https://pypi.org/project/mewpy/).

### Functions without a Python counterpart

Three functions have no replacement in Python: `getTransportRxns`, `runRobustnessAnalysis` and `runSimpleOptKnock`. The table "Deliberately not ported" on the [MATLAB vs Python](../matlab-vs-python.md) page is the reference.
