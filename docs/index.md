# RAVEN

<div class="site-hero">
  <p class="site-tagline">A toolkit for building, curating and simulating genome-scale metabolic models, available for MATLAB and Python.</p>
</div>

## Installation

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

1. In MATLAB, open the **Home** tab and click **Add-Ons**. The Add-On Explorer opens.
2. Search for [`RAVEN Toolbox`](https://www.mathworks.com/matlabcentral/fileexchange/185617), open its page and click **Add** or **Install**.
3. In the MATLAB command window, run:

   ```matlab
   checkRaven
   ```

`checkRaven` tests the installation and selects a solver. [Verify](installation/raven.md#verify) explains the output.
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
pip install raven-toolbox
python -c "import raven_toolbox; print(raven_toolbox.__version__)"
```

The second command prints the installed version.
:::
::::

[Install and upgrade](installation/index.md) describes the other installation methods, the offline package, the solvers and the checks.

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
