# raven-toolbox (Python)

raven-toolbox is the Python implementation of RAVEN, built on [cobrapy](https://opencobra.github.io/cobrapy/). It is distributed on PyPI.

## Requirements

raven-toolbox needs Python 3.11 or later and installs cobrapy and `highspy` as dependencies. The release 3.0.0b3 does not install `highspy` ([Differences in the release 3.0.0b3](index.md#differences-in-the-release-300b3)). [Requirements](index.md#requirements) lists the requirements of both toolboxes.

---

## Install

The documented release is a pre-release. PyPI also holds the stable release 0.4.0, and `pip install raven-toolbox` selects that release.

A virtual environment is recommended. It is created and activated with:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

raven-toolbox fetches KEGG data and the reconstruction binaries (BLAST+, DIAMOND and HMMER) on first use. [Download data and binaries](data-and-binaries.md) describes how to prepare a machine without network access in advance.

### From PyPI

```bash
pip install "raven-toolbox>=3.0.0b1"
```

The version specifier selects the newest release of raven-toolbox 3, which can be newer than the documented one. The option `--pre` is not needed, and it also installs pre-releases of other packages, for example numpy and scipy.

### Pinned release

```bash
pip install "raven-toolbox==3.0.0b3"
```

`pip` pins the package and not its dependencies, which can differ between two installs.

### From source

The source installation provides the latest unreleased code and is the route for contributors:

```bash
git clone --branch develop https://github.com/CompMetEng/raven-toolbox.git
cd raven-toolbox
pip install -e .
```

---

## Verify

```python
import raven_toolbox
print(raven_toolbox.__version__)
```

The import package is `raven_toolbox` with an underscore, and the PyPI distribution is `raven-toolbox` with a hyphen.

Python has no counterpart of `checkRaven`. No command tests the solver, the binaries or the downloads in advance, and a missing tool shows when a function first needs it. Two commands give partial information:

```bash
raven-toolbox-binaries --list    # prints the platform and the tools of each set
python -c "import highspy"       # fails when the HiGHS solver is not installed
```

[If a check fails](index.md#if-a-check-fails) lists the cases.

---

## Upgrade

| Method | How to upgrade |
|---|---|
| From PyPI | `pip install --upgrade "raven-toolbox>=3.0.0b1"` |
| Pinned release | Install the new version with `pip install "raven-toolbox==<version>"` |
| From source | `git pull` in the clone |

---

## Remove

| Method | How to remove |
|---|---|
| From PyPI and pinned release | `pip uninstall raven-toolbox` |
| From source | `pip uninstall raven-toolbox`, then delete the clone |

---

## Solver

[Choosing a solver](index.md#choosing-a-solver) holds the rules for the choice and the default. raven-toolbox uses the solver interface of cobrapy, which solves through optlang, so any installed solver that optlang supports can be named. The solver of the models that are created afterwards is set with:

```python
import raven_toolbox
import cobra
cobra.Configuration().solver = "gurobi"
```

Import `raven_toolbox` before the solver is set. The import makes `"highs"` available to cobrapy and sets the default solver, which replaces a choice that was made earlier.

The environment variable `RAVEN_PYTHON_SOLVER` names the solver that raven-toolbox uses in place of the default, for example `RAVEN_PYTHON_SOLVER=highs`. A model that exists already keeps its solver. `ftinit` and `run_ftinit` take a `backend` argument (`"gurobi"`, `"highs"` or `"glpk"`). The gap-filling functions use the solver of the model.

---

## Getting help

Installation problems are reported as an issue on [GitHub](https://github.com/CompMetEng/raven-toolbox/issues).
