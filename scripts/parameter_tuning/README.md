# Scripts of the parameter-tuning studies

One folder per group of pages in `docs/parameter-tuning/`. `intervals.py` has the F-score and the bootstrap interval that several scripts use, and `figures.py` draws the figures of the pages from the summary tables.

All scripts read their inputs from the current folder unless a variable is named. `HUMANGEM_ROOT` is a checkout of Human-GEM 2.2.0, and `WORK` is the folder for results. The Python scripts need raven-toolbox, pandas and Gurobi, and the MATLAB scripts need RAVEN on the path. A script that runs one case prints one line that starts with `RES` and holds the result as JSON; the cases are independent and can run in parallel.
