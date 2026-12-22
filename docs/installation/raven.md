# RAVEN (MATLAB)

The RAVEN Toolbox runs in MATLAB and works independently. It does not require the COBRA Toolbox and can interoperate with it.

## Requirements

RAVEN needs MATLAB and no additional MathWorks toolboxes. Without the Statistics and Machine Learning Toolbox, `compareMultipleModels` skips its projection and the clustering of its heatmaps. Parallel runs need the Parallel Computing Toolbox. No minimum release is stated, and continuous integration tests R2024b. [Requirements](index.md#requirements) lists the requirements of both toolboxes.

---

## Install

:::{admonition} Installing the documented release
:class: warning

This site documents a pre-release of RAVEN 3. The Add-Ons manager installs the latest stable release (RAVEN 2.x), which has [its own documentation](https://github.com/SysBioChalmers/RAVEN/wiki). The source archive, the git clone and the full package install the documented release.
:::

This page describes the development version. [Differences in the release 3.0.0b3](index.md#differences-in-the-release-300b3) lists what differs in the documented release, for example the solver and the downloads of `checkRaven`.

### Source archive

This method works without git. It downloads the archive of the tag of the documented release:

1. Download [the 3.0.0b3 archive](https://github.com/CompMetEng/RAVEN/archive/refs/tags/3.0.0b3.zip).
2. Extract it to any location.
3. In MATLAB, run `pathtool`, choose Add Folder, select the RAVEN folder and choose Save.
4. [Verify](#verify) the installation.

### Git clone

The commands clone the repository and check out the tag of the documented release. A plain `git clone` checks out the `main` branch, which holds the latest release and can be newer than the release documented on this site.

```bash
git clone --depth=1 https://github.com/CompMetEng/RAVEN.git
cd RAVEN
git fetch --depth=1 origin tag 3.0.0b3
git checkout 3.0.0b3
```

Afterwards, add the RAVEN folder to the MATLAB path and [verify](#verify).

### Full package

The full package `RAVEN-<version>-full.zip` is attached to every release on the [RAVEN releases page](https://github.com/CompMetEng/RAVEN/releases). It holds the RAVEN code, the binaries for Linux, macOS (Apple silicon and Intel) and Windows, and, from the release after 3.0.0b3, the KEGG data. It suits offline and managed machines. With 3.0.0b3, a KEGG reconstruction downloads the KEGG data ([Differences in the release 3.0.0b3](index.md#differences-in-the-release-300b3)).

1. Download `RAVEN-<version>-full.zip` and extract it to any location.
2. In MATLAB, add the RAVEN folder to the path (`pathtool`) and [verify](#verify).

[Working offline](data-and-binaries.md#working-offline) describes the use on machines without internet.

### Add-Ons manager

The installation runs from within MATLAB and needs no separate download. The installed version is the latest stable release (RAVEN 2.x), which is older than the documented release. The [RAVEN 2 documentation](https://github.com/SysBioChalmers/RAVEN/wiki) describes it.

1. Open the Home tab and select Add-Ons, then Get Add-Ons.
2. Search for RAVEN Toolbox and select Add, then Add to MATLAB.
3. [Verify the installation](#verify).

When MATLAB does not load the toolbox after step 2, `matlab.addons.enableAddon("RAVEN")` enables it.

---

(verify)=
## Verify

In the MATLAB command window:

```matlab
checkRaven
```

The first run downloads the minimal set of binaries for the platform, tests them and tests model import and export. What to look for in the output:

- The import and export lines under `Model import and export` must end in `Pass`.
- The line `Set RAVEN solver` must name a solver. `Not installed` is normal for the other solvers, and `Fail` is normal for `cobra` when the COBRA Toolbox is not initialised. The release 3.0.0b3 prints `Fail` for every solver that is not installed.
- `Not installed` lines for BLAST+, DIAMOND and HMMER are normal after a plain `checkRaven`. These tools are only downloaded by `checkRaven(false, 'full')`.
- The last line, `*** checkRaven complete ***`, also appears when there are warnings, so read the lines above it.

A successful run of the development version on Linux prints output of this form. The sample leaves out some lines, and the solver section depends on the solvers that are installed and stored. The release 3.0.0b3 has no section `Binaries` and checks BLAST+, DIAMOND and HMMER under `Essential binary executables`.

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
3. Use the [full package](#full-package) of a release, which needs no download.

MATLAB can report that it could not save the path, which is common on shared or managed installations without write access to the `pathdef.m` of MATLAB. In that case, add the line `addpath(genpath('<RAVEN folder>'))` to the file `startup.m` in the folder that the MATLAB command `userpath` prints. MATLAB runs this file at every start, and the shared path file stays unchanged. The function `addRavenToUserPath`, which is meant to write this file, does not work in the release 3.0.0b3 and in the development version.

[If a check fails](index.md#if-a-check-fails) lists more cases.

---

## Upgrade

| Method | How to upgrade |
|---|---|
| Source archive | Close MATLAB, delete the old RAVEN folder, download and extract the new archive, and run `checkRaven` |
| Git clone | The tag of the documented release does not move, so a checkout of it has nothing to pull. To follow the development branch, make the clone with `git clone --branch develop https://github.com/CompMetEng/RAVEN.git` and run `git pull` in it; `develop` can contain unreleased changes. Run `checkRaven` afterwards |
| Full package | Close MATLAB, delete the old RAVEN folder, extract the new package, and run `checkRaven` |
| Add-Ons manager | In MATLAB, open Help, then Check for Updates, select Update for RAVEN and run `checkRaven` again |

---

## Remove

| Method | How to remove |
|---|---|
| Source archive, git clone and full package | In MATLAB, run `which checkRaven` to locate the RAVEN folder, and `rmpath(genpath('<RAVEN folder>'))` and `savepath` to remove it from the MATLAB path. Then delete the folder from disk. The function `removeRavenFromPath` removes nothing on Linux |
| Add-Ons manager | Remove RAVEN from the list under Add-Ons, then Manage Add-Ons. A following call of `checkRaven` should report an unrecognised-function error, which confirms that RAVEN is off the path |

---

(choosing-a-solver-matlab)=
## Solver

[Choosing a solver](index.md#choosing-a-solver) holds the rules for the choice and the default. The commands are:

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

RAVEN can solve with the solver that the COBRA Toolbox has configured, in place of the solvers of RAVEN:

```matlab
changeCobraSolver('glpk');   % or any solver the COBRA Toolbox supports
setRavenSolver('cobra');
```

`ravenCobraWrapper` converts a model between the RAVEN struct and the COBRA Toolbox structure ([COBRA Toolbox conversion](../raven3-vs-raven-toolbox/what-each-has.md#cobra-toolbox-conversion)).

---

## Getting help

Installation problems are reported as an issue on [GitHub](https://github.com/CompMetEng/RAVEN/issues).
