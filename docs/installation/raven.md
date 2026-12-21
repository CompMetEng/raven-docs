# RAVEN (MATLAB)

The RAVEN Toolbox runs in MATLAB and works independently. It does not require the COBRA Toolbox and can interoperate with it.

## Requirements

- MATLAB. No minimum release is stated, and the code has no check that rejects an older release. `readYAMLmodel` has a fallback for releases before R2020b, `parseTaskList` calls `readcell` (R2019a) for Excel task lists, and `addIdentifierPrefix` calls `regexpPattern` (R2020b). Continuous integration tests R2024b, and older releases are not tested. No additional MathWorks toolboxes are required.
- A linear-programming solver. HiGHS is the default and is downloaded by `checkRaven`. [Gurobi](https://www.gurobi.com/) (free academic licence) is used first when it works. See [Solver](#solver).
- RAVEN does not include compiled files. `checkRaven` downloads the minimal set for the platform it runs on (HiGHS, libSBML and the polytope sampler), so the first run needs internet access. `checkRaven(false, 'full')` downloads everything for the platform, and the full package of a release holds everything for every platform for a machine without network access. [Download data and binaries](data-and-binaries.md) lists the sets, the locations and the offline preparation.

---

## Install

:::{admonition} Installing 3.0.0b3
:class: warning

This site documents RAVEN 3.0.0b3, a pre-release. The Add-Ons manager and the normal releases page of the release download offer the latest stable release (RAVEN 2.x), so neither installs 3.0.0b3. The Clone with git tab or the archive link of the Release download tab installs it.
:::

The release that follows 3.0.0b3 adds the download of binaries by `checkRaven`, its `'full'` option and the full package. 3.0.0b3 itself downloads the binaries it needs on first use.

::::{tab-set}
:::{tab-item} {octicon}`plug;1em` Add-Ons manager

The installation runs from within MATLAB and needs no separate download. The installed version is the latest stable release (RAVEN 2.x), which is older than 3.0.0b3, as the warning at the start of the [Install](#install) section states.

1. Open the Home tab and select Add-Ons, then Get Add-Ons.
2. Search for RAVEN Toolbox and select Add, then Add to MATLAB.
3. [Verify the installation](#verify).

When MATLAB does not load the toolbox after step 2, `matlab.addons.enableAddon("RAVEN")` enables it.
:::
:::{tab-item} {octicon}`download;1em` Release download

This method suits offline and managed environments. The [RAVEN releases page](https://github.com/CompMetEng/RAVEN/releases) lists stable releases, and 3.0.0b3 is a git tag without a packaged release, so the archive is downloaded directly:

1. Download [the 3.0.0b3 archive](https://github.com/CompMetEng/RAVEN/archive/refs/tags/3.0.0b3.zip), which works without git.
2. Extract it to any location.
3. In MATLAB, add the RAVEN folder to the path (`pathtool`) and [verify](#verify).
:::
:::{tab-item} {octicon}`archive;1em` Full package

The full package `RAVEN-<version>-full.zip` is attached to every release on the [RAVEN releases page](https://github.com/CompMetEng/RAVEN/releases). It holds the RAVEN code, the binaries for Linux, macOS (Apple silicon and Intel) and Windows, and the KEGG data. It suits offline and managed machines, and nothing is downloaded after the extraction.

1. Download `RAVEN-<version>-full.zip` and extract it to any location.
2. In MATLAB, add the RAVEN folder to the path (`pathtool`) and [verify](#verify).
:::
:::{tab-item} {octicon}`git-branch;1em` Clone with git

The commands clone the repository and check out the `3.0.0b3` tag. A plain `git clone` follows the `develop` branch, which can contain changes made after the pre-release documented on this site.

```bash
git clone --depth=1 https://github.com/CompMetEng/RAVEN.git
cd RAVEN
git fetch --depth=1 origin tag 3.0.0b3
git checkout 3.0.0b3
```

Afterwards, add the RAVEN folder to the MATLAB path and [verify](#verify).
:::
::::

---

(verify)=
## Verify

In the MATLAB command window:

```matlab
checkRaven
```

The first run downloads the minimal set of binaries for the platform, tests them and tests model import and export. A successful run on Linux prints output of this form (the solver section depends on the solvers that are installed and stored, and is shortened):

```text
*** THE RAVEN TOOLBOX ***
 > Installation type                    Advanced (via git)
 > Checking RAVEN release               3.0.0b3
 > Checking MATLAB release              2023a
 > Checking system architecture         glnxa64
 > Set RAVEN in MATLAB path             Pass
 > Save MATLAB path                     Pass
=== Binaries ===
 > Downloading the default binaries for glnxa64 (those that are missing)
   Run checkRaven(false,'full') to get all binaries
Downloading highsmex-1.15.1-linux-x86_64.zip... COMPLETE
Downloading libsbmlmex-5.22.0-linux-x86_64.zip... COMPLETE
Downloading polytopesampler-v1-linux-x86_64.zip... COMPLETE
   > highs                              Pass (src/external/highs)
   > libsbml                            Pass (src/external/libSBML)
   > polytope                           Pass (src/external/PolytopeSampler/resources/bin/serial)
 > Testing the binaries
   > HiGHS (callhighs)                  Pass
   > Polytope sampler (sampleCRHMC)     Pass
=== Model import and export ===
 > Checking libSBML version             5.22.0
 > Checking model import and export
   > Import SBML format                 Pass
   > Export SBML format                 Pass
   > Import YAML format                 Pass
   > Export YAML format                 Pass
   > Export Excel format                Pass
=== Model solvers ===
 > Checking for LP solvers
   > gurobi                             Not installed
   > highs                              Pass
   ...
=== Homology search executables ===
 > Checking BLAST+                      Not installed
   This is needed to run getBlast(); run checkRaven(false,'full') to download it
 > Checking DIAMOND                     Not installed
   This is needed to run getDiamond(); run checkRaven(false,'full') to download it
 > Checking HMMER                       Not installed
   This is needed to run getKEGGModelFromHomology() with a FASTA file as input; run checkRaven(false,'full') to download it
=== Compatibility ===
 > Checking function uniqueness         Pass
*** checkRaven complete ***
```

`checkRaven(false, 'full')` downloads every binary for the platform, and `checkRaven(false, 'none')` neither downloads nor tests binaries. `checkRaven` never stops with an error because of a binary. A binary that cannot be downloaded or does not work gives a warning with three ways to get it:

1. Run `downloadRavenBinaries` (or `downloadRavenBinaries('full')`) and read the reason that it reports.
2. Download the asset for the platform from the [toolbox-assets releases](https://github.com/CompMetEng/toolbox-assets/releases) and extract it into `src/external/` of the RAVEN folder, in the folder of the item.
3. Use the [full package](#install) of a release, which needs no download.

MATLAB can report that it could not save the path, which is common on shared or managed installations without write access to the `pathdef.m` of MATLAB. `addRavenToUserPath` then writes a `startup.m` that adds RAVEN to the path on every MATLAB start and leaves the shared path file unchanged. `addRavenToUserPath('overwrite', false)` appends to an existing `startup.m`, which is replaced otherwise.

---

## Upgrade

::::{tab-set}
:::{tab-item} {octicon}`plug;1em` Add-Ons manager

In MATLAB, open Help, then Check for Updates, select Update for RAVEN and run `checkRaven` again.
:::
:::{tab-item} {octicon}`download;1em` Release download

MATLAB should be closed, the old RAVEN folder deleted, the new release downloaded and extracted, and `checkRaven` run.
:::
:::{tab-item} {octicon}`git-branch;1em` Clone with git

The `3.0.0b3` tag does not move, so a checkout of it has nothing to pull. The development branch is followed with:

```bash
git checkout develop
git pull origin develop
```

`develop` can contain unreleased changes. `checkRaven` should be run afterwards.
:::
::::

---

## Remove

::::{tab-set}
:::{tab-item} {octicon}`plug;1em` Add-Ons manager

RAVEN is removed from the list under Add-Ons, then Manage Add-Ons. A following call of `removeRavenFromPath` should report an unrecognised-function error, which confirms that RAVEN is off the path.
:::
:::{tab-item} {octicon}`download;1em` Release download

```matlab
which removeRavenFromPath   % locate the installation
removeRavenFromPath         % clear RAVEN from the MATLAB path
```

The RAVEN folder is then deleted from disk.
:::
:::{tab-item} {octicon}`git-branch;1em` Clone with git

```matlab
which removeRavenFromPath   % locate the installation
removeRavenFromPath         % clear RAVEN from the MATLAB path
```

The cloned RAVEN folder is then deleted from disk.
:::
::::

---

(choosing-a-solver-matlab)=
## Solver

| Solver | LP | MILP | Licence |
|---|---|---|---|
| HiGHS | yes | yes | open source, the default, downloaded by `checkRaven` |
| Gurobi | yes | yes | free academic licence; used first by `checkRaven` when it works |
| GLPK | yes | yes (RAVEN warns; slow on large problems) | open source, downloaded when selected |
| SCIP | yes | yes | open source, downloaded when selected |
| COBRA Toolbox | yes | depends on the COBRA solver configured | depends on the COBRA solver configured |

`checkRaven` solves a small LP with each solver and stores the first one that works, in the order Gurobi, HiGHS, GLPK, SCIP and the COBRA Toolbox. A solver that was selected earlier stays selected when it still works. GLPK and SCIP are tested only when their interfaces are present or the check is `'full'`. When no solver is stored, the first solve selects HiGHS and downloads it if needed.

The functions that solve MILPs (`getMinimalMedium`, ftINIT and some gap-filling algorithms) run on HiGHS and on Gurobi. They give a warning that recommends another solver when they run on GLPK.

`setRavenSolver` sets the active solver and takes `'highs'`, `'gurobi'`, `'glpk'`, `'scip'` or `'cobra'`. It downloads the interface of HiGHS, GLPK or SCIP with `downloadRavenBinaries` when it is missing:

```matlab
setRavenSolver('gurobi');
```

The choice is a MATLAB preference, which every RAVEN folder of the MATLAB installation shares and which later sessions use. `setRavenSolver('gurobi', 'persist', false)` selects the solver for the current session only and leaves the stored preference unchanged. When the interface of the stored solver is not on the MATLAB path, the first solve stops with a message that names `checkRaven` and `setRavenSolver`.

### Gurobi

1. Install Gurobi 7.5 or later.
2. Request and download a licence. A free academic licence covers most research use.
3. Place the licence file where the installer of Gurobi says.
4. Follow the MATLAB integration instructions of Gurobi, then run `savepath` to keep the change after a restart.
5. Run `setRavenSolver('gurobi')`.

### Solving through the COBRA Toolbox

RAVEN can solve with the solver that the COBRA Toolbox has configured, in place of the bundled solvers:

```matlab
changeCobraSolver('glpk');   % or any solver the COBRA Toolbox supports
setRavenSolver('cobra');
```

`ravenCobraWrapper` converts a model between the RAVEN struct and the COBRA Toolbox structure ([COBRA Toolbox conversion](../raven3-vs-raven-toolbox/what-each-has.md#cobra-toolbox-conversion)).

---

## Getting help

Installation problems are reported as an issue on [GitHub](https://github.com/CompMetEng/RAVEN/issues).
