# Gap-filling

| Script | Task |
|---|---|
| `blocked_cutoffs.py <model>` | reactions that each flux cut-off calls blocked, against the result without a cut-off |
| `fill_problem.py <model> <replicate> <loss> <template size>` | one problem with every function of raven-toolbox; with the variable `EXPORT` the draft and the template are written for MATLAB |
| `matlab_fill.m` | the same problems with `fillGaps`; the variable `PROBLEMS` is the folder of the exported files |

`<loss>` is `random`, `genes` or `random-open` (all exchange reactions open). The models and `universal.json` are files of BiGG.
