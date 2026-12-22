# About the examples

<!-- docs-site: concept-page -->

## Executed examples

A workflow runs the code on the task pages every week and after each change, with the latest development versions of RAVEN and raven-toolbox, MATLAB and Python separately ([Guide examples](https://github.com/CompMetEng/raven-docs/actions/workflows/examples.yml)). A run fails when a block raises an error or prints another output than the page. The blocks of a page run in order in one session, so a block uses what the preceding blocks made, and a page is read from its Setup section.

One page and part of another are not executed. [Reconstruction from KEGG](kegg.md) downloads tens of megabytes and takes minutes, and the Human-GEM steps of [Context-specific models with ftINIT](init.md) take hours. Both pages quote the run that their numbers come from. A few further blocks are marked as not run on their own page, with the reason. The protocol and the legacy tutorials are not executed.

(cobrapy)=
## Functions from cobrapy

In the Python part of a page, a function that comes from cobrapy has a {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` badge that links to the cobrapy documentation, and its import line shows where it lives (`from cobra.io import read_sbml_model`). The page [Find a function](../find-a-function.md) lists the functions of cobrapy that replace a RAVEN function.
