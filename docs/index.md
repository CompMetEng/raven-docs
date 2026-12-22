# RAVEN

<div class="site-hero">
  <div class="site-logo-row">
    <img class="site-logo-light" src="_static/raven-logo.png" alt="RAVEN">
    <img class="site-logo-dark" src="_static/raven-logo-white.png" alt="RAVEN">
    <p class="site-tag">MATLAB &amp; Python</p>
  </div>
  <p class="site-tagline">A toolkit for building, curating, and simulating genome-scale metabolic models, available for MATLAB and Python. This site documents both.</p>
</div>

## Installation

Choose MATLAB or Python, then one way to install the documented release.

::::::{tab-set}
:::::{tab-item} Ⓜ️ MATLAB
:sync: matlab

::::{tab-set}
:::{tab-item} Add-Ons manager

The Add-Ons manager installs RAVEN 2.x until RAVEN 3.0 is published there, so it does not install the documented release. RAVEN 2.x has [its own documentation](https://github.com/SysBioChalmers/RAVEN/wiki). The documented release is installed from the archive, from git or from the full package. See [Add-Ons manager](installation/raven.md#add-ons-manager).
:::
:::{tab-item} Archive

Download [the archive of the tag 3.0.0b3](https://github.com/CompMetEng/RAVEN/archive/refs/tags/3.0.0b3.zip) and extract it to any folder. Git is not needed. In MATLAB, run `pathtool`, choose Add Folder, select the RAVEN folder and choose Save. Then run:

```matlab
checkRaven
```

The first run downloads the files that RAVEN needs, so it needs internet access. A successful run ends with `*** checkRaven complete ***`. The end line also appears when the run printed warnings, so read the lines above it.
:::
:::{tab-item} Git

A plain clone has the `main` branch, which holds the latest release. The commands check out the tag of the documented release:

```bash
git clone --depth=1 https://github.com/CompMetEng/RAVEN.git
cd RAVEN
git fetch --depth=1 origin tag 3.0.0b3
git checkout 3.0.0b3
```

Add the RAVEN folder to the MATLAB path and run `checkRaven`.
:::
:::{tab-item} Full package (offline)

The full package `RAVEN-<version>-full.zip` is attached to a release on the [releases page](https://github.com/CompMetEng/RAVEN/releases). It holds the binaries for every platform and, from the release after 3.0.0b3, the KEGG data. It suits machines without network access. Extract it, add the folder to the MATLAB path and run `checkRaven`. See [Full package](installation/raven.md#full-package).
:::
::::
:::::
:::::{tab-item} 🐍 Python
:sync: python

::::{tab-set}
:::{tab-item} pip

```bash
pip install "raven-toolbox>=3.0.0b1"
```

Then check the installation:

```bash
python -c "import raven_toolbox; print(raven_toolbox.__version__)"
```

The command prints the installed version. PyPI also holds the stable release 0.4.0, which `pip install raven-toolbox` selects. The version specifier selects the newest release of raven-toolbox 3, and [Pinned release](installation/python.md#pinned-release) installs a fixed one.
:::
:::{tab-item} Git

The commands install the tag of the documented release from a clone:

```bash
git clone --depth=1 --branch v3.0.0b3 https://github.com/CompMetEng/raven-toolbox.git
pip install -e raven-toolbox/
```

A clone without `--branch` has the `main` branch, and `--branch develop` selects the development version.
:::
::::
:::::
::::::

[Installation](installation/index.md) lists the requirements, how to choose a solver, how to work offline and what to do when a check fails. [Download data and binaries](installation/data-and-binaries.md) describes the minimal and the full download.

## Key features

::::{grid} 1 2 3 3

:::{grid-item-card} Homology reconstruction
:link: guide/homology
:link-type: doc

Transfers reactions from template models to a new genome, using BLAST+ or DIAMOND to find the homologous genes.
:::

:::{grid-item-card} KEGG-based reconstruction
:link: guide/kegg
:link-type: doc

Builds a draft network from the KEGG annotation of an organism or, for an organism that is not in KEGG, from its protein sequences.
:::

:::{grid-item-card} Flux analysis
:link: guide/fba
:link-type: doc

Runs flux balance analysis, flux variability analysis, gene and reaction deletions and flux sampling.
:::

:::{grid-item-card} ftINIT
:link: guide/init
:link-type: doc

Extracts a context-specific model from gene expression data. ftINIT is the successor of the legacy tINIT method.
:::

:::{grid-item-card} Gap-filling
:link: guide/gap-filling
:link-type: doc

Adds reactions from a template model so that blocked reactions carry flux, a metabolic task passes or the model grows.
:::

:::{grid-item-card} Model curation
:link: guide/quality-control
:link-type: doc

Checks the structure, the mass and charge balance, the connectivity and the metabolic tasks of a model.
:::

::::

## Quick start

The example loads yeast-GEM from [`yeast-GEM.yml`](data/yeast-GEM.yml), sets growth as the objective, limits glucose uptake to 1 mmol/gDW/h and runs FBA. The commands run in the folder that contains the file.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('yeast-GEM.yml');

model = setParam(model, 'obj', 'r_2111', 1);
model = setParam(model, 'lb', 'r_1714', -1);

sol = solveLP(model);
fprintf('Growth rate: %.4f h-1\n', sol.f);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model

# read_yaml_model returns a cobra.Model
model = read_yaml_model("yeast-GEM.yml")

model.objective = "r_2111"
model.reactions.get_by_id("r_1714").lower_bound = -1.0

# optimize is the cobrapy method
sol = model.optimize()
print(f"Growth rate: {sol.objective_value:.4f} h-1")
```
:::
::::

## Documentation

::::{grid} 1 2 2 2

:::{grid-item-card} Guide
:link: guide/index
:link-type: doc

One page per task, with examples in MATLAB and Python. Most examples are executed, and their output is checked against the text.
:::

:::{grid-item-card} API reference
:link: api/index
:link-type: doc

The help of every MATLAB function and every Python function, generated from the source.
:::

:::{grid-item-card} Installation
:link: installation/index
:link-type: doc

The requirements, installation, upgrade and removal of RAVEN and raven-toolbox, and the choice of a solver.
:::

:::{grid-item-card} MATLAB and Python
:link: matlab-vs-python
:link-type: doc

The pairing of each RAVEN function with its raven-toolbox function or its cobrapy equivalent.
:::

:::{grid-item-card} Migration
:link: migrate
:link-type: doc

What changes from RAVEN 2 to RAVEN 3, and from the MATLAB toolbox to the Python package.
:::

:::{grid-item-card} Comparison of RAVEN and raven-toolbox
:link: raven3-vs-raven-toolbox
:link-type: doc

The features that exist in one implementation alone, and the functions that return a different result in each.
:::

:::{grid-item-card} Release notes
:link: release-notes/index
:link-type: doc

The changes of each release of RAVEN and raven-toolbox.
:::

::::

## Help

::::{grid} 1 2 2 2

:::{grid-item-card} {octicon}`bug` Report a bug or request a feature
Open an issue in the repository of the implementation that it concerns.

- [RAVEN (MATLAB) issues](https://github.com/CompMetEng/RAVEN/issues)
- [raven-toolbox (Python) issues](https://github.com/CompMetEng/raven-toolbox/issues)
:::

:::{grid-item-card} {octicon}`comment-discussion` Ask a usage question
Start a discussion in the repository of the implementation that it concerns.

- [RAVEN (MATLAB) discussions](https://github.com/CompMetEng/RAVEN/discussions)
- [raven-toolbox (Python) discussions](https://github.com/CompMetEng/raven-toolbox/discussions)
:::

::::

```{toctree}
:hidden:

installation/index
guide/index
api/index
migrate
references
parameter-tuning/index
release-notes/index
maintenance
```
