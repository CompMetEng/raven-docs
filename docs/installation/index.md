# Install and upgrade

RAVEN runs in MATLAB (the RAVEN toolbox) and in Python (the package raven-toolbox). Both build models for the same workflows, some algorithms differ between them ([Defaults and evidence](../parameter-tuning/index.md)), and the workflow determines which to use.

## Start here

| Situation | Go to |
|---|---|
| I use MATLAB and install for the first time, with internet | [Source archive](raven.md#source-archive), then [Verify](raven.md#verify) |
| I use Python, with internet | [Install](python.md#install), then [verify](python.md#verify) |
| The machine has no internet, the folder is read-only, or the version must not change | [Offline and managed machines](#offline-and-managed-machines) |
| I need to know which files are downloaded and where they are stored | [Download data and binaries](data-and-binaries.md) |
| `checkRaven` printed warnings, or a Python tool is missing | [If a check fails](#if-a-check-fails) |
| I choose or change the solver | [Choosing a solver](#choosing-a-solver) |
| I upgrade or remove an installation | [MATLAB](raven.md#upgrade) and [Python](python.md#upgrade) |
| I have scripts or models from RAVEN 2 | [Upgrade from RAVEN 2](../raven3-migration.md) |
| I choose between MATLAB and Python | [Comparison of RAVEN and raven-toolbox](../raven3-vs-raven-toolbox.md) |

## Requirements

| Requirement | RAVEN (MATLAB) | raven-toolbox (Python) |
|---|---|---|
| Runtime | MATLAB, no extra MathWorks toolboxes ([details](raven.md#requirements)) | Python 3.11 or later, in a virtual environment ([details](python.md#requirements)) |
| Solver | HiGHS, downloaded by `checkRaven`; Gurobi is optional | HiGHS, installed with the package; Gurobi is optional |
| Network | The first `checkRaven` run downloads the binaries | KEGG data and tools are fetched on first use |

[Download data and binaries](data-and-binaries.md) lists what is downloaded and where it is stored.

## Differences in the release 3.0.0b3

The installation pages describe the development version of both toolboxes. The release 3.0.0b3 differs from them in these points:

| Topic | RAVEN 3.0.0b3 (MATLAB) | raven-toolbox 3.0.0b3 (Python) |
|---|---|---|
| Solvers | GLPK is included, and HiGHS is not supported. Without a stored solver, `checkRaven` selects the first that works of Gurobi, GLPK, SCIP and the COBRA Toolbox | cobrapy selects the first that is installed of Gurobi, CPLEX and GLPK. `highspy` is not installed with the package |
| Choice of the solver | `setRavenSolver` has no option `'persist'` | `RAVEN_PYTHON_SOLVER` has no effect; use `cobra.Configuration().solver`. `ftinit` has no `backend` argument |
| libSBML | Included | Installed with cobrapy, as in the development version |
| Downloads | `checkRaven` downloads BLAST+, DIAMOND and HMMER, and has no options `'full'` and `'none'`. The preference `RAVEN/binaryDir` does not exist | No bundles of BLAST+, DIAMOND and HMMER for macOS on Intel |
| Full package | [`RAVEN-3.0.0b3-full.zip`](https://github.com/CompMetEng/RAVEN/releases/tag/3.0.0b3) holds BLAST+, DIAMOND, HMMER, GLPK and libSBML for Linux, macOS and Windows, and no KEGG data | None |
| Flux sampling | `randomSampling` has no method `'crhmc'`, and the default is `'achr'` | `random_sampling` has no method `"crhmc"`, and the default is `"achr"` |

## Choosing a solver

| Solver | Licence | Suited to |
|---|---|---|
| HiGHS | Open source | The default of both toolboxes when Gurobi does not work; LP and MILP on models of any size |
| Gurobi | Free academic | Genome-scale models, ftINIT and gap-filling; used first when it works |
| GLPK | Open source | Small models; MILP on a large model is slow and warns in MATLAB (`RAVEN:glpkMILP`) |
| SCIP | Open source | MILP in MATLAB |
| COBRA Toolbox | Depends on its solver | MATLAB only; RAVEN solves with the solver that the COBRA Toolbox has configured |
| Other optlang solvers | Depends on the solver | Python only; any solver for which optlang has an interface and that is installed |

| Topic | MATLAB | Python |
|---|---|---|
| Default | `checkRaven` tests Gurobi, HiGHS, GLPK, SCIP and the COBRA Toolbox in that order and stores the first that works. A solve with no stored solver uses Gurobi if it works and HiGHS otherwise, for that session only | Gurobi when it solves a problem with more than 2000 variables, otherwise HiGHS (`highspy` is installed with the package). The licence that `pip install gurobipy` includes is limited to 2000 variables |
| Change it | `setRavenSolver`; a solver that was chosen earlier stays while it works | `RAVEN_PYTHON_SOLVER` or `cobra.Configuration().solver`, with the name that cobrapy uses for the solver. raven-toolbox solves through cobrapy and optlang, so any installed solver that optlang supports can be selected |
| MILP functions | `getMinimalMedium`, ftINIT and some gap-filling run on HiGHS and Gurobi, and warn on GLPK | `ftinit` and `run_ftinit` take a `backend` argument (`"gurobi"`, `"highs"` or `"glpk"`). The gap-filling functions solve a MILP with Gurobi for a model on the Gurobi interface, and with HiGHS for every other model |
| Commands | [RAVEN (MATLAB)](raven.md#solver) | [raven-toolbox (Python)](python.md#solver) |

[Solvers and configuration](../guide/solvers.md) shows the use in scripts.

## Offline and managed machines

| Situation | Go to |
|---|---|
| No internet on the machine or on the compute nodes | [Working offline](data-and-binaries.md#working-offline) |
| The folder or the home folder is read-only | [Working offline](data-and-binaries.md#working-offline) |
| The version must not change | MATLAB: [archive of the tag](raven.md#source-archive). Python: [pinned release](python.md#pinned-release) |

## If a check fails

### MATLAB

| Case | What to do |
|---|---|
| A binary could not be downloaded | `checkRaven` gives a warning and still ends with `*** checkRaven complete ***`. Run `downloadRavenBinaries` and read the reason that it reports; or download the asset for the platform from the [toolbox-assets releases](https://github.com/CompMetEng/toolbox-assets/releases) into `src/external/` of the RAVEN folder; or use the full package |
| There is no internet on the machine | The same three remedies; see [Working offline](data-and-binaries.md#working-offline) |
| MATLAB could not save the path | Add `addpath(genpath('<RAVEN folder>'))` to the file `startup.m`; see [Verify](raven.md#verify) |
| The folder cannot be written | See [Working offline](data-and-binaries.md#working-offline) |
| The Add-Ons manager installed RAVEN 2.x | Remove it ([Remove](raven.md#remove)) and use the archive. To keep RAVEN 2.x, use [its documentation](https://github.com/SysBioChalmers/RAVEN/wiki) |
| Gurobi does not pass | Fix the installation of Gurobi and run `checkRaven`, or select another solver with `setRavenSolver` |

### Python

| Case | What to do |
|---|---|
| `pip` installs 0.4.0 | Install with `pip install "raven-toolbox>=3.0.0b1"` |
| `import raven-toolbox` is not valid | The import name is `raven_toolbox`, with an underscore |
| A tool such as BLAST+ is missing | Run `raven-toolbox-binaries --set runtime`, or set `RAVEN_PYTHON_<TOOL>` to an installed binary (for example `RAVEN_PYTHON_BLASTP`); [Tool resolution](data-and-binaries.md#tool-resolution) lists the variables |
| The cache cannot be written | Set `XDG_CACHE_HOME` to a folder that can be written |
| A node has no internet | See [Working offline](data-and-binaries.md#working-offline) |

## Getting help

Installation problems are reported as an issue on [RAVEN](https://github.com/CompMetEng/RAVEN/issues) or [raven-toolbox](https://github.com/CompMetEng/raven-toolbox/issues).

```{toctree}
:hidden:

raven
python
data-and-binaries
../raven3-migration
../raven3-vs-raven-toolbox
```
