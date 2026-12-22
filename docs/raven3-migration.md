# Upgrade from RAVEN 2

RAVEN 3 is a breaking release. A script written for RAVEN 2 can stop with an error, or run and return a different model. The sections below list what to check first, give the calling convention for optional arguments and provide a checklist for the upgrade. Three detail pages and the page [Find a function](find-a-function.md#names-of-raven-2) hold the lists.

The comparison is with RAVEN 2.11. The statements come from a comparison of the code. The comparison with the Python package is in [Comparison of RAVEN and raven-toolbox](raven3-vs-raven-toolbox.md).

Scripts that call reconstruction, KEGG, localisation or gene-deletion functions need a check. The changes that can affect any script are in [Backward-incompatible changes](raven3-migration/backward-incompatible.md#backward-incompatible-changes). The rationale for the release is in the [v3 development review](https://github.com/CompMetEng/RAVEN/blob/develop/docs/v3_review.md).

:::{admonition} Changes to check first
:class: warning

- A homology-based or KEGG-based reconstruction call returns a different draft model without an error (see [Reconstruction: KEGG and homology pipelines](#kegg-reconstruction)).
- `ftINIT` without `transcrData.threshold` returns a different model without an error, because genes are compared with 1 TPM and not with their mean over the samples (see [Backward-incompatible changes](raven3-migration/backward-incompatible.md#backward-incompatible-changes)).
- A script that uses WoLF PSORT localisation scores raises an error (see [Backward-incompatible changes](raven3-migration/backward-incompatible.md#backward-incompatible-changes)).
:::

(calling-convention)=
## Calling convention

A RAVEN 2 function took its optional arguments by position, as in `f(model, a, b, c)`, and setting a later optional argument required every earlier one. A position N in these pages is the position among all arguments of the call, required ones included. In `f(model, a, b, c)` the model is position 1 and `a` is position 2.

In RAVEN 3 the function `utils/parseRAVENargs.m` reads the optional arguments of most functions. The required leading arguments are positional parameters. The optional arguments are collected in `varargin` and can be given by position, by name or by both:

```matlab
removeReactions(model, rxnList, true, true, true)                       % positional (RAVEN 2 style)
removeReactions(model, rxnList, "removeUnusedGenes", true)              % named
removeReactions(model, rxnList, true, "removeUnusedComps", true)        % hybrid
```

The first string argument that matches a parameter name, ignoring case, starts the name-value pairs. The arguments before it are positional and are assigned in the order of the `parseRAVENargs` specification of the function. When no argument matches, or the arguments from the first match on are not valid name-value pairs, all arguments are positional. A misspelled option name raises `parseRAVENargs:unknownName` with a list of the options when it stands next to a correct name, or when it differs in at most two letters from an option and stands where a number or a logical value is expected. More positional values than the specification has parameters raise `parseRAVENargs:tooManyArgs`. A positional argument whose value is a string equal to a parameter name has to be given in the name-value form.

A positional call keeps its meaning where the parameter order is unchanged. This holds for `importModel`, `exportModel`, `exportToExcelFormat`, `removeReactions`, `addIdentifierPrefix`, `removeIdentifierPrefix` and `exportForGit`. The functions `ftINIT`, `fillGaps`, `fitTasks` and `getModelFromHomology` append new optional parameters after the RAVEN 2 ones, so their old calls also keep their meaning. A comparison of the specifications of these functions with the RAVEN 2.11 signatures found six functions in which a positional call changes meaning or fails: `getModelFromKEGG`, `getPhylDist`, `getKEGGModelForOrganism`, `scoreModel`, `writeYAMLmodel` and `findGeneDeletions`. Each has a row in [Backward-incompatible changes](raven3-migration/backward-incompatible.md#backward-incompatible-changes).

(upgrade-checklist)=
## Upgrade checklist

1. Install RAVEN 3 and run `checkRaven`. It checks the installation type, the MATLAB release, the libSBML version, SBML import and export, the LP solvers, the BLAST+, DIAMOND and HMMER binaries, and function names that overlap with other toolboxes. It downloads HiGHS, libSBML and the polytope sampler when they are missing. `checkRaven(false, 'full')` also downloads BLAST+, DIAMOND, HMMER, the GLPK and SCIP interfaces and the KEGG data (see [Toolbox dependencies and installation](#toolbox-deps)). The function `checkInstallation` forwards to `checkRaven` and warns on every call.
2. Search the scripts for the names of RAVEN 2 that changed. The page [Find a function](find-a-function.md#names-of-raven-2) lists them, with the replacement in RAVEN 3 where there is one; [Names and folders](#names-and-folders) describes the groups. Replace or delete those calls. The wrappers in `deprecated/` (`makeSomething`, `consumeSomething`, `canProduce`, `canConsume`) work and warn once per session, as do `getINITModel` and `runINIT`.
3. Rebuild and validate every draft model from `getModelFromKEGG`, `getKEGGModelForOrganism` or `getModelFromHomology`. The default cut-offs, the KEGG data source and the best-hit criterion differ, so an unchanged call gives a different draft (see [Reconstruction: KEGG and homology pipelines](#kegg-reconstruction)). Check the positional calls of the six functions in [Calling convention](#calling-convention).
4. Convert `.xlsx` curation templates to the `.tsv` format of `curateModelFromTables`. The function `importExcelModel` does not exist in RAVEN 3 (see [Excel I/O](raven3-migration/formats-and-reconstruction.md#excel-io)).
5. Replace WoLF PSORT scores (`getWoLFScores`, or `parseScores` with `'wolf'`) with DeepLoc 2, MULocDeep, COMPARTMENTS or UniProt. The default predictor of `parseScores` differs (see [Backward-incompatible changes](raven3-migration/backward-incompatible.md#backward-incompatible-changes)).
6. Run task-based gap-filling and context-specific model extraction (`fitTasks`, `checkTasks`, `ftINIT`) with RAVEN 3 and compare the task results. Set `transcrData.threshold` in calls of `ftINIT` that relied on the mean over the samples. `simplifyModel` keeps the boundary constraint of a task on a metabolite without reactions, which RAVEN 2 removed, so the task check can give a different result in RAVEN 2 and RAVEN 3 (see [Gap-filling and context-specific model extraction](#ftinit)). The function `fitTasks` returns a third output, `failedTasks`.
7. Expect differences in YAML and SBML files on the next export of a model under version control. The changelog of RAVEN 3 lists changes in quoting, EC-code annotation and ΔG fields (see [File formats and model I/O](raven3-migration/formats-and-reconstruction.md#file-formats-and-model-io)).
8. Compare the output of the validation pipeline of the model (model size, growth rate and task results) between RAVEN 2 and RAVEN 3 before using RAVEN 3 results.

(names-and-folders)=
## Names and folders

RAVEN 3 removes 65 functions of RAVEN 2, merges or renames 8, and keeps 5 names of RAVEN 2 as wrappers. [Find a function](find-a-function.md#names-of-raven-2) lists these 78 names. These parts of RAVEN 2 have no successor:

| Part | Content |
|---|---|
| `pathway/`, `plotting/` | Drawing and colouring of pathway maps |
| `external/metacyc/` | Draft reconstruction from MetaCyc |
| `legacy/` | Import from CellDesigner and code from before RAVEN 2 |
| `software/apache-poi` | Import of models from Excel |
| `solver/qMOMA`, `solver/solveQP` | Quadratic programming |

The code of RAVEN 3 is in `src/`, in folders by function area. A script that calls RAVEN functions by name keeps working when the whole RAVEN folder, subfolders included, is on the MATLAB path. A script needs a change in three cases: it has the path of a `.m` file of RAVEN, it calls a function that was removed or merged without a wrapper, or it contains a function with the name of a RAVEN 3 function. `checkFunctionUniqueness` warns about the last case.

```{toctree}
:hidden:

raven3-migration/backward-incompatible
raven3-migration/formats-and-reconstruction
raven3-migration/new-and-environment
```
