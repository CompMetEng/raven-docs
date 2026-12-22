# Installation

RAVEN runs in MATLAB (the RAVEN toolbox) and in Python (the package raven-toolbox). Both build models for the same workflows, some algorithms differ between them ([Tuned parameter defaults](../tuned-parameters.md)), and the workflow determines which to use.

## Start here

| Situation | Go to |
|---|---|
| I use MATLAB and install for the first time, with internet | [First time in MATLAB](#first-time-in-matlab), four steps |
| I use Python, with internet | [Install](python.md#install), then [verify](python.md#verify) |
| The machine has no internet, the folder is read-only, or the version must not change | [Offline and managed machines](#offline-and-managed-machines) |
| `checkRaven` printed warnings, or a Python tool is missing | [If a check fails](#if-a-check-fails) |
| I choose or change the solver | [Choosing a solver](#choosing-a-solver) |
| I upgrade or remove an installation | [MATLAB](raven.md#upgrade) and [Python](python.md#upgrade) |

## First time in MATLAB

The steps need MATLAB and internet access. Git is not needed. The Add-Ons manager of MATLAB installs RAVEN 2.x, which has [its own documentation](https://github.com/SysBioChalmers/RAVEN/wiki), so do not use it for the documented release.

1. Download [the archive of the documented release](https://github.com/CompMetEng/RAVEN/archive/refs/tags/3.0.0b3.zip) and extract it to any folder.
2. In MATLAB, type `pathtool` in the command window. In the dialog, choose Add Folder, select the RAVEN folder and choose Save.
3. Type `checkRaven` in the command window. The first run downloads the files that RAVEN needs.
4. The run ends with `*** checkRaven complete ***`, also when there are warnings, so read the lines above it. The installation works when the lines on model import and export end in `Pass` and the line `Set RAVEN solver` names a solver. `Fail` or `Not installed` is normal for a solver that is not installed. [Verify](raven.md#verify) explains the lines.

Other ways to install are on [RAVEN (MATLAB)](raven.md#install).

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
| HiGHS | Open source | The default of both toolboxes; LP and MILP on models of any size |
| Gurobi | Free academic | Genome-scale models, ftINIT and gap-filling; used first when it works |
| GLPK | Open source | Small models; MILP on a large model is slow and warns in MATLAB (`RAVEN:glpkMILP`) |
| SCIP | Open source | MILP in MATLAB |
| COBRA Toolbox | Depends on its solver | MATLAB only; RAVEN solves with the solver that the COBRA Toolbox has configured |
| Other optlang solvers | Depends on the solver | Python only; any solver for which optlang has an interface and that is installed |

| Topic | MATLAB | Python |
|---|---|---|
| Default | `checkRaven` tests Gurobi, HiGHS, GLPK, SCIP and the COBRA Toolbox in that order and stores the first that works. A solve with no stored solver uses HiGHS | Gurobi when it is installed and licensed, otherwise HiGHS (`highspy` is installed with the package) |
| Change it | `setRavenSolver`; a solver that was chosen earlier stays while it works | `RAVEN_PYTHON_SOLVER` or `cobra.Configuration().solver`, with the name that cobrapy uses for the solver. raven-toolbox solves through cobrapy and optlang, so any installed solver that optlang supports can be selected |
| MILP functions | `getMinimalMedium`, ftINIT and some gap-filling run on HiGHS and Gurobi, and warn on GLPK | `ftinit` and `run_ftinit` take a `backend` argument (`"gurobi"`, `"highs"` or `"glpk"`). The gap-filling functions use the solver of the model |
| Commands | [RAVEN (MATLAB)](raven.md#solver) | [raven-toolbox (Python)](python.md#solver) |

[Solvers and configuration](../guide/solvers.md) shows the use in scripts.

## Offline and managed machines

[Working offline](data-and-binaries.md#working-offline) holds the one full text for both toolboxes. Each step of the subsections was verified on its own, and no complete recipe from start to finish was tested.

### Without internet

- MATLAB: use the full package of a release. It holds the binaries for every platform and, from the release after 3.0.0b3, the KEGG data ([Full package](raven.md#full-package)). With 3.0.0b3, a KEGG reconstruction downloads the KEGG data.
- Python: on a machine with internet, run `raven-toolbox-binaries --set runtime` to fetch the tools, and fetch the KEGG data as [Working offline](data-and-binaries.md#working-offline) describes. Copy the cache folder to the machine without internet. Leave `RAVEN_PYTHON_AUTOFETCH` unset there, because raven-toolbox ignores the cached tools when it is 0.

### Compute nodes without internet

1. Prepare on a login node that has internet. MATLAB: install RAVEN into a folder that the nodes can read and run `checkRaven(false,'full')`, or extract the full package there. Python: install the package into a virtual environment in a folder that the nodes can read, set `XDG_CACHE_HOME` to a folder that the nodes can read and run `raven-toolbox-binaries --set runtime`.
2. In the job, add the RAVEN folder to the MATLAB path (MATLAB), or activate the virtual environment and set the same `XDG_CACHE_HOME` (Python).

The KEGG data is fetched on first use into the same cache. In Python, `python -c "from raven_toolbox.data import ensure_kegg_data; ensure_kegg_data()"` fetches the KEGG core bundle ahead. The HMM libraries are fetched with `ensure_kegg_hmm_library`, which takes the domain.

### Read-only installs

- Python: the cache is in `$XDG_CACHE_HOME/raven_toolbox`, or in `~/.cache/raven_toolbox` when the variable is not set. Set `XDG_CACHE_HOME` to a folder that can be written.
- MATLAB: only the solver interfaces, libSBML and the polytope sampler can be stored outside the RAVEN folder. When `src/external` cannot be written, they go to a folder of the MATLAB preferences or to the temporary folder, and RAVEN finds them there. The preference `RAVEN/binaryDir` names another folder for the solver interfaces and libSBML, and is set with `setpref('RAVEN', 'binaryDir', '<folder>')` before `checkRaven`.
- MATLAB: BLAST+, DIAMOND, HMMER and the KEGG data must be in the RAVEN folder itself. Before the folder is made read-only, run `checkRaven(false, 'full')` and one reconstruction with `getKEGGModelForOrganism`, because the first reconstruction extracts the KEGG data in that folder.
- MATLAB stores its preferences in the home folder of the user. The fallback folder, `RAVEN/binaryDir` and the stored solver therefore belong to that user. A job that runs with another home folder sets them itself.

### Pinning a version

| Method | How |
|---|---|
| MATLAB, archive | [The archive of the tag 3.0.0b3](https://github.com/CompMetEng/RAVEN/archive/refs/tags/3.0.0b3.zip) |
| MATLAB, git | `git fetch --depth=1 origin tag 3.0.0b3`, then `git checkout 3.0.0b3` |
| MATLAB, full package | `RAVEN-<version>-full.zip` of a release; one fixed file |
| Python | `pip install "raven-toolbox==3.0.0b3"` |

`pip` pins the package and not its dependencies, which can differ between two installs. `pip install "raven-toolbox>=3.0.0b1"` takes the newest release of raven-toolbox 3.

## If a check fails

### MATLAB

| Case | What to do |
|---|---|
| A binary could not be downloaded | `checkRaven` gives a warning and still ends with `*** checkRaven complete ***`. Run `downloadRavenBinaries` and read the reason that it reports; or download the asset for the platform from the [toolbox-assets releases](https://github.com/CompMetEng/toolbox-assets/releases) into `src/external/` of the RAVEN folder; or use the full package |
| There is no internet on the machine | The same three remedies; see [Compute nodes without internet](#compute-nodes-without-internet) |
| MATLAB could not save the path | Add `addpath(genpath('<RAVEN folder>'))` to the file `startup.m`; see [Verify](raven.md#verify) |
| The folder cannot be written | See [Read-only installs](#read-only-installs) |
| The Add-Ons manager installed RAVEN 2.x | Remove it ([Remove](raven.md#remove)) and use the archive. To keep RAVEN 2.x, use [its documentation](https://github.com/SysBioChalmers/RAVEN/wiki) |
| Gurobi does not pass | Fix the installation of Gurobi and run `checkRaven`, or select another solver with `setRavenSolver` |

### Python

| Case | What to do |
|---|---|
| `pip` installs 0.4.0 | Install with `pip install "raven-toolbox>=3.0.0b1"` |
| `import raven-toolbox` is not valid | The import name is `raven_toolbox`, with an underscore |
| A tool such as BLAST+ is missing | Run `raven-toolbox-binaries --set runtime`, or set `RAVEN_PYTHON_<TOOL>` to an installed binary (for example `RAVEN_PYTHON_BLASTP`); [Tool resolution](data-and-binaries.md#tool-resolution) lists the variables |
| The cache cannot be written | Set `XDG_CACHE_HOME` to a folder that can be written |
| A node has no internet | See [Compute nodes without internet](#compute-nodes-without-internet) |

## Getting help

Installation problems are reported as an issue on [RAVEN](https://github.com/CompMetEng/RAVEN/issues) or [raven-toolbox](https://github.com/CompMetEng/raven-toolbox/issues).

```{toctree}
:hidden:

raven
python
```
