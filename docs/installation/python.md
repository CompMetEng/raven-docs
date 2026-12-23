# raven-toolbox (Python)

raven-toolbox is the Python implementation of RAVEN, built on [cobrapy](https://opencobra.github.io/cobrapy/). It is distributed on PyPI.

## Requirements

[Requirements](index.md#requirements) lists the requirements of both toolboxes.

---

## Install

A virtual environment is recommended. It is created and activated with:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

raven-toolbox fetches KEGG data and the reconstruction binaries (BLAST+, DIAMOND and HMMER) on first use. [Download data and binaries](data-and-binaries.md) describes how to prepare a machine without network access in advance.

### From PyPI

```bash
pip install raven-toolbox
```

### Pinned release

```bash
pip install "raven-toolbox==3.0.0"
```

`pip` pins the package and not its dependencies, which can differ between two installs.

### Full package

The full package `raven-toolbox-<version>-full.zip` is attached to the releases from 3.0.0 on the [raven-toolbox releases page](https://github.com/CompMetEng/raven-toolbox/releases). It holds the package, the binaries for Linux, macOS (Apple silicon and Intel) and Windows, the KEGG data and the other data files. The Python dependencies, for example cobrapy, are not included.

1. Download `raven-toolbox-<version>-full.zip` and extract it to any location.
2. Install the wheel in the extracted folder with `pip install raven_toolbox-<version>-py3-none-any.whl`. `pip` downloads the dependencies that are not installed.
3. Copy the folder `cache/raven_toolbox` to `~/.cache`, or to the folder in `XDG_CACHE_HOME` when that variable is set.

[Working offline](data-and-binaries.md#working-offline) describes the use on machines without internet.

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
| From PyPI | `pip install --upgrade raven-toolbox` |
| Pinned release | Install the new version with `pip install "raven-toolbox==<version>"` |
| Full package | Install the wheel of the new package, and copy its cache folder again |
| From source | `git pull` in the clone |

---

## Remove

| Method | How to remove |
|---|---|
| From PyPI, pinned release and full package | `pip uninstall raven-toolbox`. The downloaded or copied files stay in `~/.cache/raven_toolbox` until that folder is deleted |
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

The environment variable `RAVEN_PYTHON_SOLVER` names the solver that raven-toolbox uses in place of the default, for example `RAVEN_PYTHON_SOLVER=highs`. A model that exists already keeps its solver. `ftinit` and `run_ftinit` take a `backend` argument (`"gurobi"`, `"highs"` or `"glpk"`). The gap-filling functions solve a MILP with Gurobi for a model on the Gurobi interface, and with HiGHS for every other model.
