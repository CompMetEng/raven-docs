# Solvers and configuration

Most simulations on this site solve a linear program (LP). Some gap-filling functions, ftINIT and minimal media with a minimum number of components solve mixed-integer linear programs (MILPs), as does `solveLP` with `minFlux` set to 3 in MATLAB. The quadratic MOMA in [Deletions and essentiality](deletions.md) solves a quadratic program (QP). HiGHS solves LPs and MILPs, and a QP needs a solver such as Gurobi or CPLEX.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `setRavenSolver` | `Configuration`, `Model.solver` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | select the solver |
| `checkRaven` | no equivalent | test the solver |
| `solveLP` | `Model.optimize` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | solve and return a solution object |
| no equivalent | `optimize_model` | solve and return a solution with its status when the problem is infeasible, on every solver |
| no equivalent | `constraint_shadow_prices` | shadow prices of named constraints after a solve |

## Setup

The model is `smallYeast.yml` from [`docs/data/`](../data/README.md), with glucose and oxygen opened so that there is a problem to solve.

This model writes uptake as `=> metabolite`, so uptake is a positive flux and the upper bound opens it. In yeast-GEM uptake is a negative flux and the lower bound opens it ([Growth media and conditions](media.md)). Changing the wrong bound gives no error, and the model grows at zero.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('smallYeast.yml');
model = setParam(model, 'ub', {'glcIN', 'o2IN'}, [1 1000]);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model

model = read_yaml_model("smallYeast.yml")
model.reactions.get_by_id("glcIN").upper_bound = 1.0
model.reactions.get_by_id("o2IN").upper_bound = 1000.0
```
:::
::::

## Solver in use

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
fprintf('RAVEN solver: %s\n', getRavenSolver());
```

```text
RAVEN solver: ...
```

The output depends on the installation. `getRavenSolver` returns the solver that RAVEN uses: the one that `setRavenSolver` selected in this session, or the stored one. When neither exists, it selects Gurobi if it works and HiGHS otherwise, for the session only. `checkRaven` tests the solvers, stores one that works and prints its name.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra import Configuration

print("default:", Configuration().solver.__name__)
print("this model:", model.solver.__class__.__module__)
```

```text
default: ...
this model: ...
```

The output depends on the solvers that are installed. raven-toolbox sets the default when it is imported: Gurobi when it solves a problem with more than 2000 variables, and HiGHS otherwise. The licence that `pip install gurobipy` includes is limited to 2000 variables, so HiGHS is the default with it. Both lines print `raven_toolbox.utils.highs_interface` for HiGHS and `optlang.gurobi_interface` for Gurobi.

cobrapy has two levels. `Configuration()` holds the default for models created afterwards, and `model.solver` is the interface that a model uses.
:::
::::

:::{difference} MATLAB stores the solver for the installation and Python for each model
RAVEN stores the choice in the MATLAB preferences, so it persists across sessions. The preference belongs to the installation, so a script that changes it changes it for everything that runs afterwards. `setRavenSolver('gurobi', 'persist', false)` changes the solver for the current session only. cobrapy stores the choice on the model, so two models in one session can use different solvers.
:::

## Changing the solver

[Choosing a solver](../installation/index.md#choosing-a-solver) gives the rules for the choice and the default. HiGHS or GLPK runs every example on this site except the quadratic MOMA. A QP needs a solver that supports QPs, such as Gurobi or CPLEX. RAVEN has no function that solves a QP.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
setRavenSolver('highs');
```

`'highs'`, `'glpk'` and `'scip'` use interfaces that `setRavenSolver` downloads with `downloadRavenBinaries` when they are missing. `'gurobi'` needs Gurobi on the MATLAB path. `'cobra'` translates the problem to the format of the COBRA Toolbox and uses the solver last selected with `changeCobraSolver`. It requires an initialised COBRA Toolbox, which `setRavenSolver` checks, and it raises an error without storing a preference that cannot work.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
model.solver = "highs"      # or "gurobi", "glpk", "cplex", ...

from cobra import Configuration
Configuration().solver = "highs"    # the default for models loaded later
```

Assigning to `model.solver` rebuilds the problem of this model. Assigning to `Configuration().solver` changes the default for models created afterwards and leaves existing models unchanged. The available names are the optlang interfaces that are installed and `"highs"`, which raven-toolbox adds when it is imported. The environment variable `RAVEN_PYTHON_SOLVER` sets the default before Python starts.
:::
::::

## Solution objects

The two solution objects contain the same information under different names.

| MATLAB `solveLP` | cobrapy `Solution` | Meaning |
|---|---|---|
| `sol.f` | `solution.objective_value` | objective value, with the same sign in both |
| `sol.x` | `solution.fluxes` | fluxes: a vector in the order of `model.rxns`, or a Series by identifier |
| `sol.stat` | `solution.status` | how the solve ended |
| `sol.msg` | `solution.status` | message of the solver |
| `sol.sPrice`, `sol.rCost` | `solution.shadow_prices`, `solution.reduced_costs` | dual values |

In MATLAB, `sol.stat` takes the four values that [Simulating growth with FBA](fba.md#solving) lists. Only `1` means that the fluxes answer the question. In Python, `constraint_shadow_prices` returns the shadow prices of named constraints after a solve.

RAVEN returns `sPrice` and `rCost` only when `minFlux` is 0, because the second optimisation replaces the problem that the duals describe.

The balance of a metabolite is `S v = 0`, and its shadow price is the change of the optimum when the right-hand side rises by one unit, which is one unit more of the metabolite that the model has to make. When growth is the objective, a negative price means that growth falls for each unit that has to be made, and it rises by the same amount for each unit that is supplied.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = setParam(model, 'obj', 'biomassOUT', 1);
sol = solveLP(model);
fprintf('stat %d: %s\n', sol.stat, sol.msg);
fprintf('growth %.4f /h\n', sol.f);
```

```text
stat 1: Optimal solution found
growth 0.1222 /h
```

`solveLP` passes `'params'`, a struct of solver options, to the selected solver. Its field `maxRatio` belongs to RAVEN and splits badly scaled reactions before an LP is solved: `solveLP(model, 'params', struct('maxRatio', 1e6))`.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
model.objective = "biomassOUT"
solution = model.optimize()
print(f"status {solution.status}")
print(f"growth {solution.objective_value:.4f} /h")
```

```text
status optimal
growth 0.1222 /h
```

`model.solver` is the optlang problem itself, so the underlying solver is accessible for anything that cobrapy does not expose. `model.solver.problem` is the native object, and `model.solver.configuration` holds tolerances, time limits and the number of threads.
:::
::::

## Tolerance

The feasibility tolerance is the error that the solver accepts in each mass balance. RAVEN sets 1e-8 and raven-toolbox 1e-9. The default of cobrapy is 1e-7. At that value the accepted error can cover the demand for a trace component of the biomass, so the deletion of an essential gene can appear to grow. At 1e-8 and 1e-9, Gurobi and HiGHS gave the same gene deletions in five models ([Solver tolerance](../parameter-tuning/studies/solver-tolerance.md)).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
sol = solveLP(model, 'params', struct('FeasibilityTol', 1e-9));
fprintf('growth %.4f /h\n', sol.f);
```

```text
growth 0.1222 /h
```

The option applies to this call only. RAVEN translates the name for each solver. The default is 1e-8 because GLPK stops with an error on yeast-GEM at 1e-9.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
print("new models:", Configuration().tolerance)
print("this model:", model.tolerance)
```

```text
new models: 1e-09
this model: 1e-09
```

The import of `raven_toolbox` changes the default of cobrapy to 1e-9, unless the script has set another value than 1e-7 before. A model that was read before the import keeps its tolerance, so import `raven_toolbox` first or set `model.tolerance = 1e-9`. A value that is set in `Configuration().tolerance` after the import applies to the models that cobrapy creates or reads afterwards. `read_yaml_model` and `read_matlab_model` of raven-toolbox give every model 1e-9.
:::
::::

## Failed solves

An infeasible problem is the usual result of a bad edit, and the toolboxes report it differently. RAVEN sets `sol.stat` to `-1` and returns an empty flux vector. In Python with HiGHS and GLPK, `Model.optimize` returns a solution with the status `infeasible`, and `slim_optimize` returns `nan`. In Python with Gurobi, `Model.optimize` can raise an error, and `optimize_model` of raven-toolbox returns a solution with the status and `NaN` values instead.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
broken = setParam(model, 'lb', 'biomassOUT', 1);   % demand growth with no glucose
broken = setParam(broken, 'eq', 'glcIN', 0);
sol = solveLP(broken);
fprintf('stat %d: %s\n', sol.stat, sol.msg);
```

```text
stat -1: The problem is infeasible
```

`sol.f` and `sol.x` are empty, so arithmetic on them returns an empty result without an error. An infeasible solve that is not checked appears as a blank in a report.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
with model:
    model.reactions.get_by_id("biomassOUT").lower_bound = 1.0
    model.reactions.get_by_id("glcIN").bounds = (0, 0)
    print("status:", model.optimize().status)
    print("slim_optimize:", model.slim_optimize())
```

```text
status: infeasible
slim_optimize: nan
```

`slim_optimize` does not build a full solution, which makes it fast inside a loop, and it returns `nan` without a reason.
:::
::::

An infeasible model is over-constrained, and no solution satisfies the constraints as written. A feasible model with an optimum of zero is a different case. A nutrient is missing, a bound has the wrong sign, or a gap blocks the objective reaction.

:::{admonition} Troubleshooting
:class: warning

- A solver is set and missing. In MATLAB, `setRavenSolver('gurobi')` stores the preference whether or not Gurobi is present, and the failure appears at the next solve. `checkRaven` tests the solver directly.
- A large MILP runs on GLPK. This happens only when GLPK was selected, and RAVEN then warns with the identifier `RAVEN:glpkMILP`. GLPK completed ftINIT on Human-GEM ([ftINIT with the free solvers](../parameter-tuning/studies/ftinit-determinism.md#free-solvers)), and other large MILPs can stop at the time limit. Select HiGHS or Gurobi.
- Solvers give slightly different results. Alternative optima allow two solvers to return different flux distributions with the same objective value. Fix one solver for any comparison.
:::

## See also

- [Simulating growth with FBA](fba.md): the solve.
- [Growth media and conditions](media.md): the constraints that determine whether a problem is feasible.
- [Choosing a solver](../installation/index.md#choosing-a-solver): the rules for the choice and the default.
