# ftINIT

| Script | Task |
|---|---|
| `prepare.py <scaling 0 or 1> <output>` | prepares Human-GEM once, with the reactions that the tests of Human-GEM remove |
| `select_cell_lines.py` | selects 24 cell lines of DepMap 24Q4, one per tissue lineage |
| `build_model.py <json>` | one build and its task-essential genes; `builds.jsonl` has one configuration per line |
| `matlab_builds.m` | the builds with RAVEN |
| `analyse.py <Human-GEM folder>` | differences between builds and the comparison with the CRISPR screens |

`build_model.py` and `prepare.py` import `estimateEssentialGenes.py` and `taskEssentialGenes.py` from `code/test` of Human-GEM. The files of DepMap are `Model.csv`, `CRISPRGeneDependency.csv` (as `dep.csv`) and `OmicsExpressionProteinCodingGenesTPMLogp1.csv` (as `tpm.csv`).
