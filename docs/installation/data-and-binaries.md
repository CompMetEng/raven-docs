# Download data and binaries

Neither RAVEN (MATLAB) nor raven-toolbox (Python) includes the large files that it needs: they are fetched from a shared, checksummed release and stored locally. Both fetch the KEGG reference data, the libraries of profile hidden Markov models (HMMs), the executables of BLAST+, DIAMOND and HMMER, and the compiled solver of the CRHMC sampler (the polytope sampler). RAVEN also fetches the solver interfaces and libSBML. The solvers and the SBML support of raven-toolbox are Python packages. The sections below describe what is fetched, where it is kept and how each step is overridden.

Both toolboxes read from the same [`toolbox-assets`](https://github.com/CompMetEng/toolbox-assets) repository, so the KEGG data and the versions of BLAST+, DIAMOND and HMMER are the same.

## Downloaded artefacts

| Artefact | Download size | Needed for |
|---|---|---|
| KEGG core bundle (reference model and the tables of KOs, reactions and organism genes) | 51 MB | [Reconstruction from KEGG](../guide/kegg.md), both methods |
| KEGG HMM library, one per domain | 140 MB for eukaryotes, 159 MB for prokaryotes | a KEGG draft for an organism that is not in KEGG |
| KEGG taxonomy (Python) | 0.2 MB | the assignment of organisms to a domain, and `phyl_dist` |
| BLAST+ (`blastp`, `makeblastdb`) | 13 to 35 MB per platform | [Reconstruction from homology](../guide/homology.md) |
| DIAMOND | 3 to 9 MB per platform | the faster homology method |
| HMMER (`hmmsearch`) | 0.2 to 1.8 MB per platform | searching the KEGG HMM library |
| Compiled solver of the CRHMC sampler | 0.2 to 4.9 MB per platform | [Flux sampling](../guide/sampling.md) with the default method |
| Transporter data (Python) | 19 MB | `annotate_proteome` of `raven_toolbox.localization` |

In MATLAB, three sets exist:

| Set | Content | How to get it |
|---|---|---|
| Minimal | HiGHS, libSBML and the polytope sampler, for the platform of MATLAB | `checkRaven`, or `downloadRavenBinaries` |
| Full | The minimal set, the GLPK and SCIP interfaces, the OpenMP build of the polytope sampler (Linux), BLAST+, DIAMOND, HMMER and the KEGG data, for the platform of MATLAB | `checkRaven(false, 'full')`, or `downloadRavenBinaries('full')` |
| Full package | Everything above for every platform, in one ZIP file | `RAVEN-<version>-full.zip` of a release |

An item that has no build for the platform is left out of the full set without an error. In Python, nothing is downloaded until a function needs it.

## Cache locations

In Python, raven-toolbox caches under `$XDG_CACHE_HOME`, or under `~/.cache` when that variable is not set, with the same rule on every platform:

::::{tab-set}
:::{tab-item} Linux

| Item | Path |
|---|---|
| Data artefacts | `/home/<user>/.cache/raven_toolbox/data/<dataset>-<version>/` |
| Binaries | `/home/<user>/.cache/raven_toolbox/binaries/` |
:::
:::{tab-item} macOS

| Item | Path |
|---|---|
| Data artefacts | `/Users/<user>/.cache/raven_toolbox/data/<dataset>-<version>/` |
| Binaries | `/Users/<user>/.cache/raven_toolbox/binaries/` |
:::
:::{tab-item} Windows

| Item | Path |
|---|---|
| Data artefacts | `C:\Users\<user>\.cache\raven_toolbox\data\<dataset>-<version>\` |
| Binaries | `C:\Users\<user>\.cache\raven_toolbox\binaries\` |
:::
::::

The path `~/.cache` is used literally on every platform. The platform conventions (`%LOCALAPPDATA%` on Windows and `~/Library/Caches` on macOS) do not apply.

The version is part of the path, so the data of two KEGG releases can be stored beside each other. raven-toolbox downloads the KEGG release that its own version pins, which is `kegg120`. Another release is used only from a folder that is given as `artefact_dir`.

In MATLAB the files are stored in `src/external/<item>` of the RAVEN installation, each item in its own folder (`highs`, `libSBML`, `PolytopeSampler`, `blast+`, `diamond`, `hmmer`). When that folder cannot be written, for example in a read-only installation, the solver interfaces, libSBML and the polytope sampler go to a folder of the MATLAB preferences, or to the temporary folder. The MATLAB preference `RAVEN/binaryDir`, when it is set, replaces `src/external` for the solver interfaces and libSBML. BLAST+, DIAMOND and HMMER must be in `src/external`, because `getBlast`, `getDiamond` and `getKEGGModelForOrganism` run them from that folder only. The KEGG data of the full set is stored in `src/reconstruction/kegg`, and the HMM library can also be in another folder, which the argument `dataDir` of `getKEGGModelForOrganism` names.

## Tool resolution

In MATLAB, RAVEN runs the copies of BLAST+, DIAMOND and HMMER in its own folders and downloads a missing one. It does not search the `PATH`.

In Python, raven-toolbox resolves an executable in a fixed order and reaches the network at the download step:

```text
explicit binary= argument
  → environment variable (RAVEN_PYTHON_BLASTP, RAVEN_PYTHON_DIAMOND, …)
  → the PATH (a conda, apt, brew or system install)
  → download the pinned bundle, verify its SHA256, cache it
  → an error naming the conda package and the manual alternative
```

In Python, an existing installation therefore takes precedence, and the bundled copy is used on a machine without one. The environment variable of a tool is `RAVEN_PYTHON_` followed by the tool name: `RAVEN_PYTHON_BLASTP`, `RAVEN_PYTHON_MAKEBLASTDB`, `RAVEN_PYTHON_DIAMOND`, `RAVEN_PYTHON_HMMSEARCH`, `RAVEN_PYTHON_HMMBUILD`, `RAVEN_PYTHON_HMMPRESS`, `RAVEN_PYTHON_HMMSCAN`, `RAVEN_PYTHON_MAFFT` and `RAVEN_PYTHON_CDHIT`.

## Fetching before first use

A download on first use takes place inside the first run. Both toolboxes can fetch the files before that run. Every download is checked against the checksum that the manifest of toolbox-assets lists for it. In MATLAB, a file is kept unchecked with a warning when the manifest cannot be read or does not list the file.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
checkRaven                          % minimal set, then tests
checkRaven(false, 'full')           % full set for this platform
downloadRavenBinaries               % minimal set
downloadRavenBinaries('full')       % full set
downloadRavenBinaries({'blast+', 'diamond'})
```

`downloadRavenBinaries` takes `'default'`, `'full'` or a list of `'highs'`, `'glpk'`, `'scip'`, `'libsbml'`, `'polytope'`, `'polytope-openmp'`, `'kegg'`, `'blast+'`, `'diamond'` and `'hmmer'`. It skips files that are present and returns one entry per item with the folder and the reason when an item failed. It gives a warning and no error for a failed item, and a name-value argument turns the failure into an error. `checkRaven` reports each step and tests what it downloaded. When a download fails, `checkRaven` gives a warning with three remedies: run `downloadRavenBinaries` and read the reason, download the asset for the platform from the [toolbox-assets releases](https://github.com/CompMetEng/toolbox-assets/releases) into `src/external/<item>`, or use the full package of a release.
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
raven-toolbox-binaries --list           # the platform, and the tools of each set
raven-toolbox-binaries --set runtime    # blastp, makeblastdb, diamond, hmmsearch
```

The `runtime` set covers an ordinary reconstruction. The tools of the `build` set (`hmmbuild`, MAFFT and CD-HIT) serve to rebuild the KEGG HMM libraries, which end users do not do. They have no bundle on any platform, and `conda install -c bioconda hmmer mafft cd-hit` installs them on Linux and macOS.

The command skips anything that is on the `PATH` already and reports tools without a bundle for the platform without failing.
:::
::::

:::{difference} The MATLAB command also fetches the KEGG data and the Python command does not
`downloadRavenBinaries('full')` fetches the solver interfaces, libSBML, the polytope sampler, the KEGG data and the command-line tools. `raven-toolbox-binaries` fetches the command-line tools, and raven-toolbox fetches the KEGG data and the library of the CRHMC sampler on first use.
:::

## Working offline

[Offline and managed machines](index.md#offline-and-managed-machines) gives the order of the steps for each situation. Each step was verified on its own, and no complete recipe from start to finish was tested.

### MATLAB

- The full package `RAVEN-<version>-full.zip` of a release holds the binaries for every platform and, from the release after 3.0.0b3, the KEGG data. `getKEGGModelForOrganism` uses the HMM library of the package when `dataDir` points to it. For eukaryotes, use `dataDir = fullfile(findRAVENroot(), 'src', 'reconstruction', 'kegg', 'kegg120_eukaryotes')`. With another `dataDir`, the function downloads the library again.
- Alternatively, run `checkRaven(false, 'full')` on a connected machine and copy the whole RAVEN folder to the machine without internet. The binaries are in `src/external` and the KEGG data in `src/reconstruction/kegg` of that folder.
- When the folder is read-only, the solver interfaces, libSBML and the polytope sampler go to the fallback folder described under [Cache locations](#cache-locations). BLAST+, DIAMOND, HMMER and the KEGG data must be in the RAVEN folder before it is made read-only. The first run of `getKEGGModelForOrganism` extracts the KEGG data in that folder, so it needs write access as well. MATLAB stores its preferences in the home folder of the user, so the fallback folder, `RAVEN/binaryDir` and the stored solver belong to that user.
- On compute nodes, prepare the folder on a connected login node that the nodes can read, and add it to the MATLAB path in the job. A job that runs with another home folder sets `RAVEN/binaryDir` and the solver itself.

### Python

`RAVEN_PYTHON_AUTOFETCH` set to `0`, `false`, `no` or `off` stops raven-toolbox from downloading executables and the library of the CRHMC sampler. Resolution then stops at the `PATH` and raises an error that names the missing tool. A copy in the cache is not used either, so leave the variable unset on a machine that works from a copied cache. A file in the cache is used without network access. The explicit command `raven-toolbox-binaries` fetches when it is run. The variable has no effect on the KEGG data, which a function downloads when the cache lacks them. An air-gapped setup fetches once on a connected machine and copies the cache.

On compute nodes, the order is: on a connected login node, set `XDG_CACHE_HOME` to a folder that the nodes can read and run `raven-toolbox-binaries --set runtime`; in the job, set the same `XDG_CACHE_HOME`. A reconstruction from KEGG also needs the KEGG data in that cache: on the login node, `ensure_kegg_data()` of `raven_toolbox.data` fetches the KEGG core bundle, and `ensure_kegg_hmm_library` fetches the HMM library of a domain. One call of `random_sampling` on the login node stores the library of the default sampling method in the cache. Installing the package and its dependencies without network access is not covered here.

For data artefacts, an explicit directory replaces the cache. `get_kegg_model_for_organism_from_artefacts` and the related functions take an `artefact_dir=` argument, and `dataDir` of MATLAB is explicit already.

## Platform support

Every tool is invoked as a subprocess, so the availability of a native build for the platform determines the support. The bundles in `toolbox-assets` are built for Linux on x86-64, macOS on Apple silicon (arm64) and Windows on x86-64. macOS on Intel (x86-64) has bundles of BLAST+, DIAMOND and HMMER; the BLAST+ build needs macOS 14 or later, and the DIAMOND and HMMER builds macOS 13.4 or later. Linux on arm64 has no bundle. The table applies to Linux, macOS on Apple silicon and Windows. `hmmbuild`, MAFFT and CD-HIT build HMM libraries, which raven-toolbox does and RAVEN does not.

| Tool | Linux | macOS | Windows |
|---|---|---|---|
| BLAST+ | yes | yes | yes |
| DIAMOND | yes | yes | yes |
| HMMER `hmmsearch` | yes | yes | yes |

On Windows, homology reconstruction and the KEGG query path run natively, because they need these three tools. Building an HMM library needs MAFFT and CD-HIT, which have no Windows builds. Building runs in Windows Subsystem for Linux 2 (WSL2), with Python and the binaries both inside it, because raven-toolbox calls the resolved executable directly and does not translate paths between Windows and WSL.

:::{admonition} Troubleshooting
:class: warning

| Problem | Possible reason | Solution |
|---|---|---|
| A machine without network | The first reconstruction needs to download files, which fails without a network. | Fetch on a connected machine and copy the files. In MATLAB, run `checkRaven(false, 'full')` and copy the RAVEN folder. In Python, copy `~/.cache/raven_toolbox`. |
| An unexpected version of a tool in Python | The `PATH` takes precedence over the pinned bundle, so a conda environment with an old BLAST+ supplies it without a message. | Point the `RAVEN_PYTHON_*` variable at the intended binary. |
| A read-only or unusual home directory in Python | The cache follows `XDG_CACHE_HOME`. | Set `XDG_CACHE_HOME` to a writable location on a shared or containerised machine. |
| Building HMM libraries on Windows | MAFFT and CD-HIT have no Windows builds. | Use WSL2 with Python and the binaries both inside it. |
| Disk space | The HMM libraries are the largest item, and the first KEGG model build needs a few hundred MB of working space beyond the download. | Free the space, or store the files elsewhere. In MATLAB, a `dataDir` on another disk holds the HMM library. In Python, `XDG_CACHE_HOME` sets the folder ([Cache locations](#cache-locations)). |
:::

## See also

- [Reconstruction from KEGG](../guide/kegg.md): the workflow that fetches the KEGG artefacts.
- [Reconstruction from homology](../guide/homology.md): the workflow that needs BLAST+ or DIAMOND.
- [RAVEN (MATLAB)](raven.md) and [raven-toolbox (Python)](python.md).
- [Update the KEGG assets](updating-kegg-assets.md): how the maintainers publish the assets of a new KEGG release.
- [Update the binary bundles](updating-binaries.md): how the maintainers publish the BLAST+, DIAMOND and HMMER bundles.
