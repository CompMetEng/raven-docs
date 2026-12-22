# Solvers and configuration

Most simulations on this site solve a linear program (LP). Some gap-filling functions, ftINIT and minimal media with a minimum number of components solve mixed-integer linear programs (MILPs), as does `solveLP` with `minFlux` set to 3 in MATLAB. The quadratic MOMA in [Deletions and essentiality](deletions.md) solves a quadratic program (QP). HiGHS solves LPs and MILPs, and a QP needs a solver such as Gurobi or CPLEX.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `setRavenSolver` | `Configuration` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | select the solver |
| `checkRaven` | no equivalent | test the solver |
| `solveLP` | `Model.optimize` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | solve and return a solution object |
| `optimizeProb` | `Model.solver` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | solve a problem that the toolbox built |
| no equivalent | `switch_to_scipy`, `repair_scipy_problem` | use the scipy (HiGHS) solver on a model of any size |
| no equivalent | `fast_solver_while_building`, `edit_on_fast_solver` | build and edit a large model on GLPK, then return to scipy |
| no equivalent | `optimize_model` | solve and return a solution with its status when the problem is infeasible, on every solver |
| no equivalent | `constraint_shadow_prices` | shadow prices of named constraints, on every solver |

## Setup

The model is `smallYeast.yml` from [`docs/data/`](../data/README.md), with glucose and oxygen opened so that there is a problem to solve.

In this model, the uptake reactions are written as `=> metabolite` and are closed at `[0 0]`. Uptake is a positive flux, and an uptake reaction is opened by raising its upper bound. Lowering the lower bound instead gives a model that solves, reports success and grows at zero.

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

The sign convention is the opposite of the one in yeast-GEM, where uptake is a negative flux through an exchange reaction. A model uses the convention of its author, and the direction in which the equation is written determines which bound opens the reaction. [Growth media and conditions](media.md) works with the other convention.

## Solver in use

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
fprintf('RAVEN solver preference: %s\n', getpref('RAVEN', 'solver'));
```

```text
RAVEN solver preference: ...
```

This is the solver stored on the installation, and the output is therefore elided. A choice made with `'persist', false` holds for the session and is not shown here. `getpref` gives an error when no solver is stored. `checkRaven` tests the solvers, stores one that works and prints its name.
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

The output depends on the solvers that are installed. raven-toolbox sets the default when it is imported: Gurobi when it is installed and licensed, and HiGHS otherwise. Both lines print `raven_toolbox.utils.highs_interface` for HiGHS and `optlang.gurobi_interface` for Gurobi.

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
setRavenSolver('highs');    % 'glpk', 'gurobi', 'scip', or 'cobra' to hand over to the COBRA Toolbox
```

The accepted values are `'highs'`, `'glpk'`, `'gurobi'`, `'scip'` and `'cobra'`. `'highs'`, `'glpk'` and `'scip'` use interfaces that `setRavenSolver` downloads with `downloadRavenBinaries` when they are missing. `'gurobi'` needs Gurobi on the MATLAB path. `'cobra'` translates the problem to the format of the COBRA Toolbox and uses the solver last selected with `changeCobraSolver`. It requires an initialised COBRA Toolbox, which `setRavenSolver` checks, and it raises an error without storing a preference that cannot work.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
model.solver = "glpk"       # or "highs", "gurobi", "cplex", "osqp", ...

from cobra import Configuration
Configuration().solver = "glpk"     # the default for models loaded later
```

Assigning to `model.solver` rebuilds the problem of this model. Assigning to `Configuration().solver` changes the default for models created afterwards and leaves existing models unchanged. The available names are the optlang interfaces that are installed and `"highs"`, which raven-toolbox adds when it is imported.
:::
::::

## The scipy solver

::::{python} In MATLAB, `setRavenSolver('highs')` selects HiGHS.
The scipy interface of optlang solves with HiGHS, which ships with SciPy, so a Python environment has a solver without a further installation. cobrapy selects it with `model.solver = "scipy"`. Its interface behaves differently from the others in three ways that matter for a model of genome-scale size:

- It numbers the variables of the problem by column, and after a variable is removed some names keep an old column. Fluxes are then read from the wrong columns, or raise an `IndexError`, and a later removal deletes the wrong column of the matrix. Removals run when the next problem is built, so the error appears in code that removed nothing itself.
- It stores the coefficient matrix densely and copies it for every added or removed variable or constraint. Building or editing a model of thousands of reactions takes hours.
- After a solve that finds no optimum it returns no values, and `Model.optimize` fails with a `TypeError` instead of returning a solution with a status.

`switch_to_scipy` moves a model to a solver that does not have these problems: a sparse problem that numbers the columns correctly, keeps the coefficients in dictionaries and gives HiGHS a sparse matrix, and returns NaN values with the status after a solve without an optimum. A model that is already on the scipy solver and is edited directly is repaired with `repair_scipy_problem`, before the first removal. `edit_on_fast_solver` runs structural edits on GLPK inside a `with` block and converts the model back, and `fast_solver_while_building` makes GLPK the default solver for the models that are created inside the block.

`optimize_model` is `Model.optimize` for every solver: when the solver reports a status that is not optimal, it returns a solution with that status and NaN values, where Gurobi and the scipy interface raise an error. `constraint_shadow_prices` returns the shadow prices of named constraints, such as the balance of a metabolite, on every solver, including the scipy interface, where `Metabolite.shadow_price` raises an error and `Solution.shadow_prices` holds `NaN`.
::::

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

RAVEN solves through `solveLP` with HiGHS, GLPK, Gurobi or SCIP and has no scipy solver. A failed solve returns `sol.stat` of `-1`, as shown under Failed solves below.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.utils.solver import (
    constraint_shadow_prices, optimize_model, switch_to_scipy,
)

fast = model.copy()
switch_to_scipy(fast)
print("solver:", fast.solver.__class__.__module__)
print(f"growth: {optimize_model(fast).objective_value:.4f} /h")
price = constraint_shadow_prices(fast, ["GLC_c"])
print(f"shadow price of the glucose balance: {price[0]:.4f}")

with fast:
    fast.reactions.get_by_id("biomassOUT").lower_bound = 1.0
    fast.reactions.get_by_id("glcIN").bounds = (0, 0)
    print("infeasible:", optimize_model(fast).status)
```

```text
solver: optlang.scipy_interface
growth: 0.1222 /h
shadow price of the glucose balance: -0.1222
infeasible: infeasible
```

`switch_to_scipy` keeps the objective and its direction. [Solution objects](#solution-objects) explains the sign of a shadow price. Without the sign, the price of the glucose balance is the growth per unit of glucose, which is the growth rate with a glucose uptake of 1.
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

In MATLAB, `sol.stat` takes four values: `1` for solved to optimality, `0` for feasible without a proof of optimality, `-1` when no feasible solution was found, and `-2` for solved with a failure of the flux minimisation (`minFlux`) afterwards. Only `1` means that the fluxes answer the question.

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

`solveLP` builds a problem struct in the COBRA format and passes it to `optimizeProb`, which calls the selected solver. `optimizeProb` is called directly to solve a problem that the toolbox built, such as the MILPs inside gap-filling. It takes two name-value arguments: `'params'`, a struct that is passed to the solver, and `'verbose'`, which shows the progress of a MILP. RAVEN uses one field of `params` itself and does not pass it on. `maxRatio` applies to LPs, splits badly scaled columns through auxiliary metabolites before solving and leaves the feasible region unchanged.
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

The status, `sol.stat` (Python `solution.status`), should be checked before a number is used.

An infeasible model is over-constrained, and no solution satisfies the constraints as written. A feasible model with an optimum of zero is a different case. A nutrient is missing, a bound has the wrong sign, or a gap blocks the objective reaction.

:::{admonition} Troubleshooting
:class: warning

- A solver is set and missing. In MATLAB, `setRavenSolver('gurobi')` stores the preference whether or not Gurobi is present, and the failure appears at the next solve. `checkRaven` tests the solver directly.
- A large MILP runs on GLPK. This happens only when GLPK was selected, and RAVEN then warns with the identifier `RAVEN:glpkMILP`. One ftINIT extraction of Human-GEM took 2182 s with GLPK, which stopped at its time limits, and 92 s with Gurobi ([benchmark](../parameter-tuning/studies/init-solver-benchmark.md)). Select HiGHS or Gurobi.
- Fluxes are read after a solve that is not optimal. In MATLAB, `sol.stat` of `0` means that a feasible point was found without a proof of optimality, and `-2` means that the parsimonious step failed after an optimal first solve. Both return numbers.
- Solvers give slightly different results. Alternative optima allow two solvers to return different flux distributions with the same objective value. Fix one solver for any comparison.
:::

## See also

- [Simulating growth with FBA](fba.md): the solve.
- [Growth media and conditions](media.md): the constraints that determine whether a problem is feasible.
- [Choosing a solver](../installation/index.md#choosing-a-solver): the rules for the choice and the default.
