(backward-incompatible-changes)=
# Backward-incompatible changes

The changes below were found by comparing RAVEN 2.11 with RAVEN 3 in the code. They are grouped into changes that raise an error, changes that give a different result without an error, changes to error and warning identifiers, changes that raise warnings, and installation changes. The changelog of RAVEN 3 lists further bug fixes.

## Changes that raise errors

| RAVEN 2 usage | RAVEN 3 behaviour |
|---|---|
| `importExcelModel(...)` | Removed. Use `curation/curateModelFromTables.m` (input format `.tsv`). Alternatively convert the template to SBML and read it with `importModel`, or to YAML and read it with `readYAMLmodel` (see [Excel I/O](#excel-io)) |
| `importModel(...)` on SBML Level < 3, on Level 3 without FBC version 2, or on any SBML without FBC | Raises an error. The accepted format is SBML Level 3 Version 1 with FBC package version 2 (see [SBML I/O](#sbml-io)) |
| `exportToExcelFormat(model, fileName)` where `fileName` has no file name or no extension | RAVEN 2 exported tab-delimited text. RAVEN 3 raises the error "only export to xlsx format is supported" for every extension other than `.xlsx`, an empty one included. RAVEN 2 already raised this error for a file name with a different extension |
| `exportToTabDelimited(...)` | Removed |
| `getWoLFScores(...)` | Removed, with all WoLF PSORT support |
| `parseScores(..., 'wolf', ...)` | Raises an error whose message names `'deeploc'`, `'mulocdeep'`, `'compartments'` and `'uniprot'`. RAVEN 3 has no function that reads WoLF PSORT output files |
| `qMOMA(...)`, `solveQP(...)` | Removed. RAVEN 3 has no code that depends on `quadprog` of the Optimization Toolbox |
| `findGeneDeletions(...)` with `analysisType`, `refModel` or `oeFactor` | The arguments are removed together with `qMOMA` (MOMA-based over-expression analysis), and so are the test types `'sgo'` and `'dgo'`. Single and double gene deletion (`sgd`, `dgd`) by flux balance analysis (FBA) remain. More than the `'testType'` argument raises `parseRAVENargs:tooManyArgs` |
| `checkRxn(...)` | Removed without a direct successor. To find why a reaction cannot carry flux, use `gapfilling/findLeakMetabolite.m`, `gapfilling/canExchange.m` or `gapfilling/checkProduction.m` |
| `dispEM(...)`, `followFluxes(...)`, `followChanged(...)`, `printModel(...)`, `mapCompartments(...)`, `getExpressionStructure(...)`, `getMetsInComp(...)` | Removed. [Find a function](../find-a-function.md#names-of-raven-2) gives the replacements where one exists |
| Any function in `external/metacyc/` | Folder removed, with the 7 functions of the MetaCyc-based reconstruction. RAVEN 3 has no replacement |
| Any function in `pathway/` or `plotting/` | Folders removed, with 16 functions for visualisation and plotting, such as `drawMap`, `drawPathway`, `markPathwayWithFluxes` and `setOmicDataToRxns`. RAVEN 3 has no replacement; the COBRA Toolbox and Escher provide plotting |
| Any function in `legacy/` | Folder removed. RAVEN 3 has no replacement |
| `getGenesFromKEGG`, `getMetsFromKEGG`, `getRxnsFromKEGG`, `constructMultiFasta`, `getWSLpath`, `getBlastFromExcel` | Removed (see [Reconstruction: KEGG and homology pipelines](#kegg-reconstruction)) |
| `getToolboxVersion(...)` | Removed as a function of its own. It is a local function of `exportForGit` |
| `parallelPoolRAVEN(...)` | Renamed `parallelWorkersRAVEN`, with a different output. RAVEN 2 returned `[ps, oldPoolAutoCreate]`, and RAVEN 3 returns the number of workers for `parfor` |
| `getModelFromKEGG(keggPath, keepSpontaneous, keepUndefinedStoich, keepIncomplete, keepGeneral)` | Raises `parseRAVENargs:tooManyArgs`, because `keggPath` is removed and the function has four optional parameters |
| `getKEGGModelForOrganism(...)` with 13 to 15 positional arguments | The parameters `nSequences` and `seqIdentity` are removed. A call with 14 or 15 arguments raises `parseRAVENargs:tooManyArgs`. A non-empty 13th argument, which is `nSequences` in RAVEN 2, is read as `globalModel` |
| `getPhylDist(keggPath, onlyInKingdom)` | Raises `parseRAVENargs:tooManyArgs`, because `keggPath` is removed |
| `writeYAMLmodel(model, fileName, preserveQuotes, sortIds)` with four arguments | Raises `parseRAVENargs:tooManyArgs`. The RAVEN 3 signature is `(model, fileName, sortIds)` |
| `scoreModel(...)` with `'best'` at position 7, 8 or 9 among all arguments, or with `hpaLevelScores` at position 9 | `'best'` raises `RAVEN:badInput`, and `hpaLevelScores` at position 9 raises an error, because positions 7 to 9 are `isozymeScoring`, `complexScoring` and `multipleCellScoring` in RAVEN 3 (see [Gene scoring with `scoreModel`](#gene-scoring-with-scoremodel)) |

## Changes that alter results without an error

The same call on the same model gives a different output. Positions count all arguments of the call, required ones included: in `scoreModel(model, hpaData, arrayData, tissue, celltype, ...)` the model is position 1 and `celltype` is position 5.

### Argument positions and defaults that change meaning

| Function | RAVEN 3 behaviour |
|---|---|
| `getModelFromKEGG(keggPath)` to `getModelFromKEGG(keggPath, keepSpontaneous, keepUndefinedStoich[, keepIncomplete])` | A call with one to four positional arguments shifts. The first argument, `keggPath` in RAVEN 2, is read as `keepSpontaneous` and has no effect. Each later argument is read as the next parameter in the RAVEN 2 order, so a different class of reactions is removed |
| `getPhylDist(keggPath)` | `keggPath` is read as `'onlyInKingdom'` and has no effect. The function returns the full distance matrix |
| `writeYAMLmodel(model, fileName, true)` | The third argument is read as `sortIds`, so the IDs are sorted. RAVEN 2 read it as `'preserveQuotes'` |
| `scoreModel` | The default score of a reaction with an `and` rule differs, positions 7 to 11 hold other arguments, and a gene that is absent from the data receives `NaN` instead of `-Inf`. [Gene scoring with `scoreModel`](#gene-scoring-with-scoremodel) gives the table of positions and the call that returns the RAVEN 2 scores |
| `parseScores(file)` | The default predictor is `'deeploc'`. RAVEN 2 used `'wolf'`. |
| `randomSampling(model, n)` | The default `method` is `'crhmc'`, and `'achr'` runs with a warning if the compiled solver cannot be provided. RAVEN 2 ran the random-objective method, which `'randomObjective'` selects. The output `goodRxns` is empty for `'crhmc'`, `'achr'` and `'chrr'`. The function has the parameters `nObjectives`, `seed`, `method`, `thinning` and `nBurnin` and a third output, `info` |
| `getModelFromHomology`, `strictness=3` | The best hit is the hit with the highest bitscore. RAVEN 2 selected the hit with the lowest E-value. No parameter selects the criterion (see [Reconstruction: KEGG and homology pipelines](#kegg-reconstruction)) |
| `getModelFromHomology` with several templates | Without `preferredOrder`, the templates are used in the order of `models`, and a gene gives reactions from one template. RAVEN 2 included the reactions of all templates, which `'preferredOrder','all'` does |
| `getModelFromHomology`, `minLen` | The default is `100`. In RAVEN 2 it was `200` |
| `getKEGGModelForOrganism`, `cutOff` | The default is `10^-30`. In RAVEN 2 it was `10^-50` |
| `getKEGGModelForOrganism`, `minScoreRatioG` | The default is `1`, so a gene keeps its best KO. In RAVEN 2 it was `0.8` |
| `ftINIT` and `scoreModel`, expression reference | Without `threshold`, genes are compared with 1 TPM. RAVEN 2 used the mean of each gene over all samples, which `transcrData.threshold = mean(transcrData.levels,2,'omitnan')` sets ([study](../parameter-tuning/studies/ftinit-expression-reference.md)). `getINITModel` uses the mean |
| `sortModel`, `sortReversible` | The default is `false`, so reversible reactions keep their direction. In RAVEN 2 it was `true`. Use `sortModel(model, 'sortReversible', true)` for the RAVEN 2 result |
| `optimizeProb`, feasibility tolerance | The default is `1e-8`. In RAVEN 2 it was `1e-9` |
| Selection of reactions or metabolites in `addExchangeRxns`, `addTransport`, `copyToComps`, `setExchangeBounds`, `constructEquations`, `convertToIrrev`, `haveFlux`, `getAllowedBounds`, `canExchange`, `getElementalBalance` and `getMinNrFluxes` | An empty cell array or an empty mask selects nothing. `[]` or no argument selects all. In RAVEN 2, every empty value selected all |
| `getDiamond` | DIAMOND returns up to 500 hits per protein. RAVEN 2 used the default of DIAMOND, 25 |
| `addRavenToUserPath`, `overwrite` | The default is `false`, and the other lines of an existing `startup.m` stay. In RAVEN 2 it was `true`, and the file was replaced |

### Corrected behaviour

| Function | RAVEN 3 behaviour |
|---|---|
| `getModelFromHomology`, merging of gene-reaction rules (GPR) | Gene substitution uses exact tokens. RAVEN 2 used regular expressions or `strrep` |
| `removeGenes`, `addRxns` | `removeGenes` evaluates the rule as a tree, so isozymes and complexes are handled. This includes a rule that is not in disjunctive normal form: `(G1 or G2) and G3` without `G3` closes the reaction, where RAVEN 2 skipped the rule with a warning. A rule that cannot be parsed stays unchanged and gives a warning. `addRxns` recognises the operators as whole words, so a gene ID such as `band1` stays whole. RAVEN 2 matched substrings |
| `solveLP` | An unbounded problem returns `stat` 0, `f` `Inf` and a feasible flux vector. RAVEN 2 returned `stat` -1 with the message that the problem is infeasible |
| `convertToIrrev`, `getMinNrFluxes`, `solveLP` with `minFlux`, `haveFlux` and the INIT functions | A reaction with a negative lower bound is reversible. RAVEN 2 used the field `rev` only |
| `convertToIrrev` | The reverse copy of a reaction has the opposite objective coefficient. In RAVEN 2 it was 0 for a positive coefficient |
| `checkModelStruct` | A field with another length than its identifiers is an error, which also stops the export functions. RAVEN 2 did not compare the lengths |
| `replaceMets` | Metabolite names that differ only in case are different metabolites. RAVEN 2 ignored the case |
| `addRxns`, `changeRxns`, `addRxnsGenesMets`, `constructEquations` | Stoichiometric coefficients keep all their digits. RAVEN 2 wrote them with 5 significant digits |
| `expandModel` | The rule is parsed with `grRuleToDNF`. A rule that cannot be parsed (`RAVEN:badGrRule`) stays unchanged and its reaction is listed in `rxnToCheck`. A rule that expands to more than 10000 isozymes raises `RAVEN:grRuleTooComplex`. RAVEN 2 split the rule string at `' or '` and `' and '` (see [Parsing of gene-reaction rules](#gpr-parsing)) |
| `findPotentialErrors` | The changelog of RAVEN 3 states that the check uses a parse tree (see [Parsing of gene-reaction rules](#gpr-parsing)) |
| `changeGrRules(..., 'replace', false)` onto a reaction without genes | Produces a valid grRule. RAVEN 2 wrapped the new rule as `() or (X)`, which RAVEN 3 cannot parse |
| `simplifyModel` | Keeps the boundary constraint (`b`) of a task on a metabolite without reactions. RAVEN 2.11 removed such metabolites, so the task check can give a different result in RAVEN 3 (see [Gap-filling and context-specific model extraction](#ftinit)) |
| `simplifyModel` with `constrainReversible` on a model without a reversible reaction | The step changes nothing. RAVEN 2 raised an error, because `getAllowedBounds` takes an empty reaction list as all reactions (the error is taken from the changelog) |
| `ftINITInternalAlg` | With `allowExcretion` true, the metabolite balance is constrained to `S*v >= 0`. RAVEN 2 had the sense of the constraint inverted. The largest flux in the on/off constraints is the larger bound of the reaction, up to 1000. RAVEN 2 used 100 for every reaction |
| `ravenCobraWrapper` | The conversion of `grRules` to the COBRA `rules` field works on gene IDs that contain regular-expression metacharacters. RAVEN 2 did not escape them (see [RAVEN⇄COBRA interoperability](#raven-cobra-interoperability)) |
| `mergeCompartments` | The merged metabolite is the copy in compartment `s` or, failing that, the copy whose ID sorts first in character code order, with every field of that copy. RAVEN 2 kept the copy that came first in `model.mets` |

The [changelog](https://github.com/CompMetEng/RAVEN/blob/develop/CHANGELOG.md) lists further bug fixes that can change results.

## Gene scoring with `scoreModel`

RAVEN 2 has `INIT/scoreComplexModel.m` and `hpa/scoreModel.m`. RAVEN 3 has one `scoreModel`, which the legacy method tINIT and its replacement ftINIT call with different settings. A call written for `hpa/scoreModel.m` differs as follows (checked against 2.11).

RAVEN 2 scored a reaction by the best or the average score over all its genes. RAVEN 3 applies `isozymeScoring` (default `'max'`) to the `or` parts and `complexScoring` (default `'min'`) to the `and` parts of the rule, so a reaction with an `and` rule gets a different default score.

Positions count all arguments of the call, required ones included. In `scoreModel(model, hpaData, arrayData, tissue, celltype, ...)` the model is position 1 and `celltype` is position 5.

| Position | RAVEN 2 | RAVEN 3 |
|---|---|---|
| 7 | `multipleGeneScoring` (`'best'` or `'average'`, default `'best'`) | `isozymeScoring` (`'min'`, `'max'`, `'median'` or `'average'`, default `'max'`) |
| 8 | `multipleCellScoring` (`'best'` or `'average'`, default `'best'`) | `complexScoring` (same values, default `'min'`) |
| 9 | `hpaLevelScores` | `multipleCellScoring` (`'max'` or `'average'`, default `'max'`) |
| 10 | none | `hpaLevelScores` |
| 11 | none | `dataPrecedence` (`'gene'` or `'reaction'`, default `'gene'`) |

A call with `'best'` at position 7, 8 or 9 raises `RAVEN:badInput`, and a `hpaLevelScores` structure at position 9 raises an error. The value `'average'` at position 7 is read as `isozymeScoring`, which does not apply to `and` rules. The value `'average'` at position 8, which RAVEN 2 read as `multipleCellScoring`, is read as `complexScoring` without an error. The average then runs over the genes of an `and` rule, and RAVEN 2 averaged over the cell types.

With `dataPrecedence` set to `'gene'`, RAVEN 3 scores each gene from its HPA data and otherwise from the array data. RAVEN 2 ignored the array data of a reaction when one of its genes had HPA data, which is `'reaction'` in RAVEN 3. A gene that is absent from the data receives `NaN` in `geneScores`, and RAVEN 2 returned `-Inf`. The function `getINITModel` converts `NaN` back to `-Inf` and passes `'max'` for `isozymeScoring` and for `complexScoring`, and `'reaction'` for `dataPrecedence`. These settings give the default reaction scores of the RAVEN 2 `hpa/scoreModel`:

```matlab
arrayData.threshold = mean(arrayData.levels, 2, 'omitnan');   % the default is 1 TPM
rxnScores = scoreModel(model, hpaData, arrayData, tissue, celltype, ...
    'complexScoring', 'max', 'dataPrecedence', 'reaction');
```

The scores can still differ for a gene that was measured in some cell types of the tissue and not in others. RAVEN 2 counted a missing cell type as 0, and RAVEN 3 leaves it out. For the RAVEN 2 value `'average'` of `multipleGeneScoring`, set both `isozymeScoring` and `complexScoring` to `'average'` in this call. The result equals that of RAVEN 2 for rules that contain only `and` or only `or`.

## Changes to error and warning identifiers

RAVEN 2 raised its errors through `dispEM` without an identifier, and printed its warnings as text. RAVEN 3 replaces `dispEM` with `error()` and `warning()` calls, and raises most errors with an identifier, such as `RAVEN:badInput`. Warnings are MATLAB warnings. A `try/catch` block that compares message text should compare `err.identifier` instead. Warnings with the identifier `RAVEN:warning` can be switched off with `warning('off', 'RAVEN:warning')`.

## Changes that raise warnings

- `getINITModel` and `runINIT`, the functions of the legacy tINIT method, issue a one-time notice with the identifier `RAVEN:legacyMethod` that points to `ftINIT`. `warning('off','RAVEN:legacyMethod')` silences it. The help text of both functions states that the function remains supported, although the changelog of RAVEN 3 marks both as deprecated (see [Gap-filling and context-specific model extraction](#ftinit)).
- `makeSomething`, `consumeSomething`, `canProduce` and `canConsume` are wrappers in the folder `deprecated/` around `findLeakMetabolite` and `canExchange`. They issue a one-time `RAVEN:deprecated` warning that they will be removed in the next major release.
- `checkInstallation` is `checkRaven` in RAVEN 3, moved from `installation/` to the repository root, with the same signature: `[currVer, installType] = checkRaven(developMode, checkBinaries)`. The wrapper `checkInstallation` forwards every argument and output to `checkRaven` and issues a `RAVEN:deprecated` warning that names `checkRaven` on every call. The wrapper will be removed in the next major release.

## Installation changes

RAVEN 3 downloads its solver interfaces, binaries and KEGG data instead of holding them in the repository. [Download data and binaries](../installation/data-and-binaries.md) lists what is downloaded, when, and how to work offline, and [Toolbox dependencies and installation](#toolbox-deps) gives the dependency comparison.
