# Comparison of RAVEN and raven-toolbox

RAVEN exists in two implementations: the MATLAB toolbox RAVEN 3 and the Python package raven-toolbox. The sections below help a reader who chooses between them or ports a workflow from one to the other.

- RAVEN runs in MATLAB without the COBRA Toolbox.
- raven-toolbox is built on [cobrapy](https://cobrapy.readthedocs.io/), and a model is a `cobra.Model`.

The implementations differ in function names, in functions that a single one of them has, in the form of the results and in the results of some functions. [Features of one implementation](#features-of-one-implementation) covers the functions that exist in a single implementation. [Differences in results between functions](raven3-vs-raven-toolbox/same-function-different-answer.md) covers functions that exist in both and return different results.

## Choosing an implementation

Each condition below favours the implementation named next to it. Both implementations provide homology and KEGG reconstruction, metabolic tasks, gap-filling, ftINIT, compartment assignment and model comparison.

| Condition | Implementation |
|---|---|
| The surrounding code is Python | raven-toolbox |
| The model is used with cobrapy tools as a `cobra.Model` | raven-toolbox |
| The KEGG artefacts are built from a specified KEGG release (requires a KEGG FTP subscription) | raven-toolbox |
| The surrounding code is MATLAB | RAVEN |
| A model built with the legacy tINIT method, which ftINIT replaces, is reproduced | RAVEN |
| Dynamic flux balance analysis (FBA) is run with `runDynamicFBA` | RAVEN |
| A model is converted in memory to the COBRA Toolbox structure with `ravenCobraWrapper` | RAVEN |

A model can also be exchanged by file. The function `read_matlab_model` of raven-toolbox reads a COBRA Toolbox `.mat` file as well as a RAVEN `.mat` file, and `write_matlab_model` writes the RAVEN layout.

## Name differences

RAVEN uses `camelCase` and raven-toolbox uses `snake_case`. Many pairs differ only in this way, and others have a different name. Examples:

| RAVEN | raven-toolbox |
|---|---|
| `getBlast` | `run_blast` |
| `addRxns` | `add_reactions_from_equations` |
| `addRxnsGenesMets` | `add_reactions_from_model` |
| `fillGaps` | several functions (see [Gap-filling functions](raven3-vs-raven-toolbox/same-function-different-answer.md#gap-filling-functions)) |

The function `add_reactions_from_equations` takes a sequence of mappings with the keys `id`, `equation`, `name`, `bounds`, `gene_reaction_rule` and `subsystem`. This corresponds to the `equations` form of the `rxnsToAdd` struct of `addRxns`. The form of `addRxns` with `mets` and `stoichCoeffs` has no counterpart, and the metadata fields of the struct, such as `eccodes`, `rxnMiriams` and `rxnNotes`, are not keys of the mapping.

The page [Find a function](find-a-function.md) is generated at build time from the sources of both implementations. It lists each RAVEN function with its counterpart in raven-toolbox or cobrapy, and states where the functions of a pair return different results. Two more tables list the functions that exist in MATLAB only, with the reason, and in Python only.

## Form of results

RAVEN functions return structs or several output arguments. Many raven-toolbox functions return dataclasses, for example `GapFillResult`, `TaskResult` and `ElementalBalance`, and others return a model or a list, for example `ftinit` and `add_reactions_from_equations`. Porting a call therefore changes how the result is read, in addition to the name.

## Solvers

The two implementations set the solver differently.

| Aspect | RAVEN | raven-toolbox |
|---|---|---|
| Configuration | `setRavenSolver('gurobi')` | `cobra.Configuration().solver = 'gurobi'` |
| Solvers | HiGHS, GLPK, Gurobi, SCIP and the COBRA Toolbox solvers. `setRavenSolver` downloads the interfaces of HiGHS, GLPK and SCIP when they are missing | Any solver that cobrapy supports through optlang |
| Free licence | Gurobi (academic) | Gurobi (academic) |
| Open-source solver without a separate installation | HiGHS, downloaded by `checkRaven` | HiGHS, installed with raven-toolbox |

[Choosing a solver](installation/index.md#choosing-a-solver) gives a recommendation by model size. In the measurements of the parameter-tuning studies, the ftINIT extraction of raven-toolbox returned different reaction sets for different solvers, seeds and thread counts. [Alternative optima of mixed-integer problems](raven3-vs-raven-toolbox/same-function-different-answer.md#alternative-optima-of-mixed-integer-problems) gives the conclusion for a port. The figures are in [ftINIT on different solvers](parameter-tuning/studies/init-solver-benchmark.md) and [ftINIT reproducibility with `resolve_ties` and `prove_abs_gap`](parameter-tuning/studies/ftinit-determinism.md).

## Features of one implementation

[Find a function](find-a-function.md) lists every function that exists in one implementation, with the reason for those in MATLAB only. The features below need more than a line.

### Building the KEGG artefacts

raven-toolbox builds the KEGG reference files. It parses a KEGG release into tables of reactions and compounds, assembles the reference model with `build_reference_model`, builds the FASTA sets and HMM libraries per KEGG Orthology (KO) entry, and derives the phylogenetic distance matrix. The download of a KEGG release requires a KEGG FTP subscription.

RAVEN loads the published files and does not build them. `buildGlobalKEGGModel` joins a downloaded bundle onto the reference model, and the phylogenetic distance matrix is a file included with RAVEN (`keggPhylDist.mat`). `getModelFromKEGG` therefore loads what `build_reference_model` builds.

### Curated localization

Three features of raven-toolbox have no counterpart in RAVEN: `localization.relocate_reactions`, which places reactions in compartments chosen by a curator and repairs the model around that decision; `localization.triage_localization`; and the `confidence` module, which scores the localization, the equation and the gene association of a reaction and stores the scores in the reaction notes.

### Legacy tINIT method

`getINITModel` and `runINIT` are the legacy tINIT method, which ftINIT replaces. RAVEN keeps them for models built with them, so such a model is reproduced in MATLAB ([Context-specific models with ftINIT](guide/init.md)). raven-toolbox has ftINIT only, as a design decision.

### COBRA Toolbox conversion

`ravenCobraWrapper` converts a model in memory between the RAVEN structure and the COBRA Toolbox structure, and a round trip drops some fields. The model of raven-toolbox is a `cobra.Model`, which needs no conversion, and cobrapy writes the COBRA layout to a file.

### Dynamic FBA

`runDynamicFBA` has no counterpart in raven-toolbox by design. Python packages for dynamic FBA include [dfba](https://pypi.org/project/dfba/) and [mewpy](https://pypi.org/project/mewpy/).
