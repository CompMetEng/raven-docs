# Settings of the analysis functions

`settings_matlab.m` and `settings_python.py` run one case each and print one line that starts with `RES`. The MATLAB script reads the cases from the file named by `RUNS`, and the Python script takes one case as its argument.

| Case | Fields |
| --- | --- |
| FSEOF | `fseof;model;target;anaerobic;levels;solver` |
| OptKnock (MATLAB) | `ok;model;target;anaerobic;deletions;minGrowth;relative` |
| Dynamic FBA (MATLAB) | `dfba;model;inoculum` |
| Blocked reactions | MATLAB `blk;model`, Python `blk;model;tolerance;open_exchanges` |
| Random objectives | MATLAB `ro;model;rule;replaceBoundsWithInf;minFlux;nObjectives;seed;solver`, Python `ro;model;seed` |

The MATLAB run of `blk` writes `<model>.blk.json` to `WORK`, which the Python run reads. The rule `R2` of random objectives reads the reactions of the loopless rule from `<model>.good.json`, written by the method `prep_good` of `../sampling/sample_python.py`. `THREADS` is the number of threads.

`compare_fseof.py <folder>` compares the FSEOF targets of the outputs `matlab*.txt` and `python*.txt` in the folder.
