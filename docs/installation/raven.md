# RAVEN (MATLAB)

The RAVEN Toolbox runs in MATLAB and works independently. It does not require the COBRA Toolbox and can interoperate with it.

## Requirements

Without the Statistics and Machine Learning Toolbox, `compareMultipleModels` skips its projection and the clustering of its heatmaps. Parallel runs need the Parallel Computing Toolbox. No minimum release is stated, and continuous integration tests R2024b. [Requirements](index.md#requirements) lists the requirements of both toolboxes.

---

## Install

### Add-Ons manager

The installation runs within MATLAB. The Add-On holds the RAVEN code and the binaries for Linux, macOS (Apple silicon and Intel) and Windows. The KEGG data is downloaded when a KEGG reconstruction needs it, or by `checkRaven(false, 'full')`.

1. In MATLAB, open the **Home** tab and click **Add-Ons** in the section **Environment**. The Add-On Explorer opens.
2. Search for [`RAVEN Toolbox`](https://www.mathworks.com/matlabcentral/fileexchange/185617), open its page and click **Add** or **Install**.
3. [Verify](#verify) the installation.

When MATLAB does not load the toolbox after step 2, `matlab.addons.enableAddon("b72bdf44-6c9d-41a2-a300-e6832dea6651")` enables it. The argument is the identifier of the Add-On of RAVEN 3.

RAVEN 2 is [another entry](https://www.mathworks.com/matlabcentral/fileexchange/112330) in the Add-On Explorer, and MATLAB does not update it to RAVEN 3. Uninstall the Add-On of RAVEN 2 before the installation ([Remove](#remove)).

### Source archive

This method installs a fixed version and works without git:

1. Download [the 3.0.0 archive](https://github.com/CompMetEng/RAVEN/archive/refs/tags/3.0.0.zip).
2. Extract it to any location.
3. In MATLAB, run `pathtool`, choose Add Folder, select the RAVEN folder and choose Save.
4. [Verify](#verify) the installation.

### Git clone

The `main` branch holds the latest release:

```bash
git clone --depth=1 https://github.com/CompMetEng/RAVEN.git
```

The option `--branch 3.0.0` checks out the tag of that release instead, which stays at the same version.

Afterwards, add the RAVEN folder to the MATLAB path and [verify](#verify).

### Full package

The full package `RAVEN-<version>-full.zip` is attached to every release on the [RAVEN releases page](https://github.com/CompMetEng/RAVEN/releases). It holds the RAVEN code, the binaries for Linux, macOS (Apple silicon and Intel) and Windows, and the KEGG data. It suits offline and managed machines.

1. Download `RAVEN-<version>-full.zip` and extract it to any location.
2. In MATLAB, add the RAVEN folder to the path (`pathtool`) and [verify](#verify).

[Working offline](data-and-binaries.md#working-offline) describes the use on machines without internet.

---

(verify)=
## Verify

In the MATLAB command window:

```matlab
checkRaven
```

The first run downloads the binaries of the minimal set that the installation does not hold, tests them and tests model import and export. What to look for in the output:

- The import and export lines under `Model import and export` must end in `Pass`.
- The line `Set RAVEN solver` must name a solver. `Not installed` is normal for the other solvers, and `Fail` is normal for `cobra` when the COBRA Toolbox is not initialised.
- `Not installed` lines for BLAST+, DIAMOND and HMMER are normal after a plain `checkRaven` of a source archive or git clone. `checkRaven(false, 'full')` downloads these tools, and so does the first function that needs them.
- The last line, `*** checkRaven complete ***`, also appears when there are warnings, so read the lines above it. It is missing when another RAVEN version is on the MATLAB path: `checkRaven` then stops with an error and prints the steps to keep one version ([Two RAVEN versions](#two-raven-versions)).

A successful run prints output of this form. The sample leaves out most lines and sections, and the solver section depends on the solvers that are installed and stored.

```text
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
*** checkRaven complete ***
```

`checkRaven(false, 'full')` downloads every binary for the platform, and `checkRaven(false, 'none')` neither downloads nor tests binaries; a function that needs a missing one downloads it later ([Fetching before first use](data-and-binaries.md#fetching-before-first-use)). `checkRaven` never stops with an error because of a binary. A binary that cannot be downloaded or does not work gives a warning that names three remedies, which [If a check fails](index.md#if-a-check-fails) lists.

MATLAB can report that it could not save the path, which is common on shared or managed installations without write access to the `pathdef.m` of MATLAB. In that case, run `addRavenToUserPath`. The function writes the RAVEN folders to the file `startup.m` in the folder that the MATLAB command `userpath` prints, and keeps the other lines of the file. MATLAB runs this file at every start, and the shared path file stays unchanged. An Add-On needs no saved path.

[If a check fails](index.md#if-a-check-fails) lists more cases.

---

## Two RAVEN versions

RAVEN 2 and RAVEN 3 have functions with the same names, so only one of them can be used at a time. `checkRaven` stops in two cases:

| Error | Meaning | What to do |
|---|---|---|
| `RAVEN:multipleVersions` | Another RAVEN folder or Add-On is on the MATLAB path | Follow the steps that `checkRaven` prints above the error. They name the version and folder of each installation, and the commands to keep RAVEN 3 or to return to RAVEN 2 |
| `RAVEN:mixedInstallation` | The folder of RAVEN 3 also holds another RAVEN version, for example because an archive was extracted over an old folder | Extract RAVEN 3 in a new, empty folder and run `checkRaven` there. The MATLAB path was not changed |

`removeRavenFromPath('<RAVEN folder>')` removes one installation from the path and deletes no files. An Add-On returns to the path at the next start of MATLAB until it is uninstalled. GECKO 4 needs RAVEN 3, and GECKO 3 needs RAVEN 2.

---

## Upgrade

| Method | How to upgrade |
|---|---|
| Add-Ons manager | On the **Home** tab, open **Help** and click **Check for Updates**. Click **Update** for RAVEN Toolbox, then run `checkRaven` |
| Add-On of RAVEN 2 | [Uninstall it](#remove), then install RAVEN 3 with the [Add-Ons manager](#add-ons-manager). [Upgrade from RAVEN 2](../raven3-migration.md) lists what to change in scripts |
| Source archive | Close MATLAB, delete the old RAVEN folder, download and extract the new archive, and run `checkRaven` |
| Git clone | Run `git pull` in the clone, then `checkRaven`. A checkout of a tag has nothing to pull. A clone made with `--branch develop` follows the development branch, which can contain unreleased changes |
| Full package | Close MATLAB, delete the old RAVEN folder, extract the new package, and run `checkRaven` |

---

## Remove

| Method | How to remove |
|---|---|
| Add-Ons manager | Before MATLAB R2025a: on the **Home** tab, open the menu of **Add-Ons**, click **Manage Add-Ons** and uninstall RAVEN Toolbox. From R2025a: open the **Add-Ons** panel in the left sidebar, and uninstall RAVEN Toolbox with its **Options** button. A following call of `checkRaven` should report an unrecognised-function error, which confirms that RAVEN is off the path |
| Source archive, git clone and full package | In MATLAB, run `which checkRaven` to locate the RAVEN folder, and `removeRavenFromPath('<RAVEN folder>')` to remove it from the MATLAB path. Then delete the folder from disk |

---

(choosing-a-solver-matlab)=
## Solver

[Choosing a solver](index.md#choosing-a-solver) holds the rules for the choice and the default. The commands are:

`setRavenSolver` sets the active solver and takes `'highs'`, `'gurobi'`, `'glpk'`, `'scip'` or `'cobra'`. It downloads the interface of HiGHS, GLPK or SCIP with `downloadRavenBinaries` when it is missing:

```matlab
setRavenSolver('gurobi');
```

The choice is a MATLAB preference, which every RAVEN folder of the MATLAB installation shares and which later sessions use. `setRavenSolver('gurobi', 'persist', false)` selects the solver for the current session only and leaves the stored preference unchanged. When the interface of the stored solver is not on the MATLAB path, the first solve downloads it for HiGHS, GLPK and SCIP. For Gurobi, it stops with a message that names `checkRaven` and `setRavenSolver`.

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

`ravenCobraWrapper` converts a model between the RAVEN struct and the COBRA Toolbox structure ([COBRA Toolbox conversion](../raven3-vs-raven-toolbox.md#cobra-toolbox-conversion)).
