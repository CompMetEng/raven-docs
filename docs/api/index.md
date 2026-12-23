# Function reference

The help of every function of RAVEN (MATLAB) and raven-toolbox (Python), generated from the source of each toolbox on the branch that this site tracks.

| Page | Content |
|---|---|
| [Find a function](../find-a-function.md) | Every function name with its counterpart in the other language or in cobrapy, and the names of RAVEN 2 that changed |
| [MATLAB API (RAVEN)](matlab/index.md) | One page per category, such as reconstruction, manipulation and input / output |
| [Python API (raven-toolbox)](python/index.md) | One page per package, with the same categories |
| [Differences in results between functions](../raven3-vs-raven-toolbox/same-function-different-answer.md) | Functions that exist in both toolboxes and return different results |
| [YAML file format](../yaml-format.md) | The model file that both toolboxes read and write |

Each page of the two APIs starts with a table of its functions. The entry of a function has its call, its summary, links and its help. The links lead to the counterpart in the other language, to the guide pages that use the function and to its source file.

## How the two compare

| | RAVEN (MATLAB) | raven-toolbox (Python) |
|---|---|---|
| Naming | `camelCase` (`getModelFromHomology`) | `snake_case` (`get_model_from_homology`) |
| Returns | multiple outputs `[a,b] = f(...)` | one return value; objects often mutated in place |
| Indexing | 1-based | 0-based |
| Model object | RAVEN `model` struct | `cobra.Model` with RAVEN extensions |

[Comparison of RAVEN and raven-toolbox](../raven3-vs-raven-toolbox.md) helps to choose between the two. The defaults that differ are on the page [Defaults and evidence](../parameter-tuning/index.md).

```{toctree}
:hidden:

../find-a-function
matlab/index
python/index
../raven3-vs-raven-toolbox/same-function-different-answer
../yaml-format
```
