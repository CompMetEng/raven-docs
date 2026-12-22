# RAVEN

<div class="site-hero">
  <p class="site-tagline">A toolkit for building, curating and simulating genome-scale metabolic models, available for MATLAB and Python.</p>
</div>

## Installation

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

Download [the archive of the tag 3.0.0b3](https://github.com/CompMetEng/RAVEN/archive/refs/tags/3.0.0b3.zip) and extract it to any folder. Git is not needed. In MATLAB, run `pathtool`, choose Add Folder, select the RAVEN folder and choose Save. Then run:

```matlab
checkRaven
```

The first run downloads the files that RAVEN needs, so it needs internet access. [Verify](installation/raven.md#verify) explains the output. The Add-Ons manager installs RAVEN 2.x and not the documented release ([Add-Ons manager](installation/raven.md#add-ons-manager)).
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
pip install "raven-toolbox>=3.0.0b1"
python -c "import raven_toolbox; print(raven_toolbox.__version__)"
```

The second command prints the installed version. The version specifier selects the newest release of raven-toolbox 3. Without it, `pip install raven-toolbox` selects the older release 0.4.0.
:::
::::

[Install and upgrade](installation/index.md) describes the installation with git, the offline package, the solvers and the checks.

## Where to start

- New to these models: [What is a genome-scale model?](guide/genome-scale-models.md)
- Coming from RAVEN 2: [Upgrade from RAVEN 2](raven3-migration.md) and [Find a function](find-a-function.md#names-of-raven-2)
- Reviewing a result: [Defaults and evidence](parameter-tuning/index.md), [Differences in results between functions](raven3-vs-raven-toolbox/same-function-different-answer.md) and [Citations](references.md)

## All tasks

```{task-list} guide/index
```

## Help

- Ask a usage question: discussions of [RAVEN (MATLAB)](https://github.com/CompMetEng/RAVEN/discussions) and [raven-toolbox (Python)](https://github.com/CompMetEng/raven-toolbox/discussions)
- Report a bug or request a feature: issues of [RAVEN (MATLAB)](https://github.com/CompMetEng/RAVEN/issues) and [raven-toolbox (Python)](https://github.com/CompMetEng/raven-toolbox/issues)

```{toctree}
:hidden:

installation/index
guide/index
api/index
Defaults and evidence <parameter-tuning/index>
```
