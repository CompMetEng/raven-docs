# RAVEN documentation: design & content guide

> **This is a living document, and it is the source of intent.** It describes how
> the RAVEN documentation site *should* be designed and what it *should*
> contain; it is a set of instructions, not a description of the current state
> of `develop`. When the site and this document disagree, treat this document as
> the target and bring the site in line (not the other way round). Keep it
> updated as decisions are made; record new decisions in the decisions log and
> move resolved items out of "open questions".

> **⚠️ Before doing any work in this repo, pull all remotes first**: the
> superproject *and* every submodule. The submodules are updated frequently
> (including automatically), so local state goes stale quickly; never build on a
> stale checkout:
>
> ```bash
> git fetch --all --prune
> git checkout develop && git pull --ff-only
> git submodule sync --recursive
> git submodule update --init --recursive
> ```

## 1. Purpose

A single, dual-language documentation site for **RAVEN** that serves both the
**MATLAB** toolbox and the **Python** package (**raven-toolbox**) from one place,
so a user can learn a concept once and apply it in either language. The site is
built with [Sphinx](https://www.sphinx-doc.org/), [MyST](https://myst-parser.readthedocs.io/)
Markdown and the [PyData theme](https://pydata-sphinx-theme.readthedocs.io/), and
published on Read the Docs.

## 2. Guiding principles

- **Dual-language parity.** MATLAB and Python are presented side by side
  throughout: paired API entries, and examples in both languages with one switch
  in the header.
- **Single source of truth.** API documentation is extracted directly from the
  function help in each toolbox's source, so it never
  drifts from the code. The source repos are tracked as **git submodules**.
- **Source of truth follows the active branch.** The RAVEN submodule tracks
  **`develop`** and raven-toolbox tracks **`develop`**. RAVEN's modular
  folder layout (`reconstruction`, `manipulation`, `analysis`, …) mirrors
  raven-toolbox's package structure, so the two line up by category.
- **Don't reinvent cobrapy.** Where the Python version intentionally relies on
  [cobrapy](https://cobrapy.readthedocs.io/) instead of providing its own
  function, the site links to the cobrapy equivalent rather than duplicating it.
- **Low maintenance.** Pages that can be generated (the API reference) are
  generated at build time; prose pages are hand-written and kept short.
- **Living, curated content.** Protocols and tutorials are a growing, curated
  set: quality over quantity.

## 3. Technical foundation

- Sphinx + MyST Markdown + PyData theme, with `sphinx-design` for tabs, grids
  and badges; Read the Docs build (`.readthedocs.yaml`, `docs/conf.py`,
  `requirements.txt`).
- Function help in both toolboxes uses **NumPy-style docstrings** so it renders
  as structured argument/return tables.
- The API reference is **generated at build time** by `scripts/gen_api_pages.py`,
  called from `docs/conf.py`. It reads the help statically from submodule source
  (no MATLAB runtime, no installed package) and writes a cobrapy-style autoapi,
  one page per category, with MATLAB and Python paired by name.
- Submodules: `RAVEN` (branch `develop`), **raven-toolbox** (branch
  `develop`), `hanpo-GEM` (branch `main`).
- The site follows the `docs-site` standard of
  [CompMetEng/skills](https://github.com/CompMetEng/skills). The scripts in
  `scripts/` are copies of `docs-site/scripts` there, and what is specific to
  this site is in `scripts/project.yml`, `scripts/curated_pairs.yml` and
  `scripts/known_names.txt`. A change to a script is made in the plugin first.
- Read the Docs and `.github/workflows/docs-build.yml` build with warnings as
  errors; `docs-build.yml` also runs `scripts/check_site.py` and
  `scripts/check_names.py`.

## 4. Site structure

### 4.1 Home (first page)

The home page has a tagline that names both tools, the announcement banner, and then five sections with these headings, in this order:

- **Installation.** One tab per language, MATLAB first, with a tab per way to install in each: Add-Ons manager, Archive, Git and Full package for MATLAB, pip and Git for Python. The commands install the tag of the documented release, which the page states. The pip tab says why a pre-release needs `--pre`. A link leads to the Installation page.
- **Key features.** Six cards, each linking into the guide, with one sentence pattern.
- **Quick start.** One example in both languages, MATLAB first, with a sentence that says what it does and where its data is (a link to `docs/data/yeast-GEM.yml`), and the unit `h-1`.
- **Documentation.** Cards for the guide, the API reference, Installation, MATLAB and Python, Migration and Release notes, and the comparison of RAVEN and raven-toolbox, each with one sentence.
- **Help.** Two cards, one to report a bug or request a feature and one to ask a usage question, each with a link per repository.

The home page makes clear that both a MATLAB and a Python version exist and that the site documents both. It holds no papers, no citation block, no source code section, no licence text and no DOI: the papers, the citation paragraph and the licence are on `references.md`, which the sidebar links. The banner names the documented version, that it is a pre-release, the stable version with the way to install it and its documentation (the wiki of SysBioChalmers/RAVEN), and links the upgrade page and the release notes.

### 4.2 Installation

An **Installation** section at the root of the sidebar, before the Guide, with an overview page and a **separate page per
version**. The two version pages share the sub-headings Requirements, Install, Verify, Upgrade, Remove and Solver. The pages describe the development version, and the overview page has a table of the points in which the documented release differs. The pages for maintainers (assets and binaries, KEGG assets) are not in the Installation toctree; `maintenance.md` lists them.

- **RAVEN (MATLAB).** Requirements, then the **three install methods**: the
  MATLAB Add-Ons manager, a release download, and `git clone`, plus
  verifying (`checkRaven`), **upgrading** (per method) and **removing**
  (`removeRavenFromPath`).
- **Python (raven-toolbox).** Requirements, `pip install raven-toolbox`,
  development install, verifying, **upgrading** and **removing**, and solver
  configuration via cobrapy.
- A shared **Choosing a solver** table lives on the overview page. Each site gives one sentence of reason for its advice on GLPK, and the table names every solver the guide documents.

### 4.3 MATLAB vs Python versions

Explain the relationship between the two implementations:

- They have **large overlap**, but there are differences.
- The **MATLAB** version works **completely independently**, including
  independently of the COBRA Toolbox, although `ravenCobraWrapper` can translate
  between the RAVEN and COBRA model formats.
- The **Python** version (raven-toolbox) is built **on top of cobrapy**.
- As a result there are **MATLAB-only functions**, many of which are not ported
  because cobrapy already covers that functionality.

The generated page `docs/find-a-function.md` holds the names. It is described in [4.6](#46-api-reference).

### 4.4 Guides

Three sets of worked material, kept distinct because they serve different
readers. `docs/protocol/index.md` is the landing page and says which is which.

#### 4.4.1 User guide (`docs/guide/`)

Short, task-focused pages modelled on the cobrapy documentation: **one job per
page**, three to eight functions, numbered so they can be referred to. Both
languages are on **one page**, and the switch in the header shows both or one of
them; the prose is identical, and side by side a reader sees where raven-toolbox has no counterpart
because cobrapy already covers it. Two parallel trees would double the
maintenance and drift.

Twenty-eight numbered pages are written, in six groups (Foundations, Simulation, Building and curating, Reconstruction, Analysis and repair, Comparing and engineering). The guide index and the sidebar use the same groups. The pages are: what a genome-scale model is, getting started, model structure, I/O,
FBA, media and conditions, solvers, comparison with measured conditions, building, editing, quality control,
tINIT/ftINIT, deletions, tasks, gap-filling, flux variability, sampling,
combining and simplifying, comparison, the steps of a reconstruction, homology reconstruction and KEGG
reconstruction, engineering targets, table-driven curation, biomass and
annotation, and the pooled and SLIME lipid models. Omics integration is part of the tINIT/ftINIT page. Not yet
written: localization.

Conventions:

- **Page anatomy.** Title and one-paragraph statement of the task; a
  "Functions" table (MATLAB | Python | note) linking into the API
  reference (`scripts/autolink.py` adds the links at build time: every name in
  the table and the first mention per section in the prose); setup; two to five numbered steps, each with an example in both languages and
  its real output; "Troubleshooting"; "See also".
- **cobrapy is marked, three ways** (the page `docs/guide/executed-examples.md` explains the badge; the guide index does not): a badge in the function table linking to
  cobrapy's docs, an explicit import in the snippet
  (`from cobra.io import read_sbml_model`), and a line of prose wherever the
  MATLAB example would make a cobrapy call look like RAVEN's. A reader who thinks
  `get_by_id` is raven-toolbox's searches the wrong reference.
- **Never fake a pairing.** Where nothing equivalent exists, the example says so.
  `scripts/check_names.py` lists names that resolve to neither toolbox.
- **Differences are the content.** Where the two toolboxes genuinely disagree,
  for example `getExchangeRxns` counting 273 exchanges where `model.exchanges`
  counts 270, say so on the page.

#### 4.4.2 Protocols

Published pipelines followed end to end. Currently the homology-based
reconstruction of *H. polymorpha* (`hanpo-GEM`), MATLAB only.

#### 4.4.3 Legacy tutorials

See §4.5.

#### 4.4.4 Executed examples

The guide has a page of its own, `docs/guide/executed-examples.md`, that describes this; the guide index does not.

Every snippet in the user guide is run on each commit and compared with the
output printed beneath it, in **both** languages (`scripts/run_examples.py`,
`.github/workflows/examples.yml`).

- Python runs in-process; MATLAB runs one session per page, driven by
  `matlab-actions/run-command` because that is what licenses MATLAB on a
  GitHub-hosted runner.
- **The examples run on GLPK**, which the runner selects for both languages
  (`scripts/project.yml`). Blocks
  needing a MILP carry `<!-- run-examples: needs-gurobi -->` and run where a
  Gurobi WLS licence is configured (`GUROBI_WLS*` secrets), skipped elsewhere.
- `<!-- run-examples: skip -->` and `skip-file` opt out, and the page states why:
  a missing toolbox, an hour-long preparation, a KEGG download.
- Output is normalised before comparison: MATLAB warnings are flattened (the
  runner's terminal is narrower than a developer's), and solver chatter is
  stripped; Gurobi's banner names the machine's licence.
- **The two languages are compared to each other.** A value printed under the same
  label with the opposite sign in the other language is reported. Each CI job runs
  one language and compares it with the documented output of the other. This is the one thing the
  per-block check cannot see: a snippet that runs cleanly and prints a wrong
  number still matches the wrong number written beneath it, which is how
  `growth: -0.0809 /h` once shipped beside `0.0809`.
- **What none of it catches:** a page where both tabs are wrong the same way. The
  solvers page once opened an uptake in the wrong direction and both tabs agreed
  on zero growth. Only reading catches that.

Data lives in `docs/data/` with provenance in its README: the two small yeast
models from `RAVEN/tutorial`, yeast-GEM v9.1.0 pinned in both formats, RAVEN's
starter model, a condition file and a task list. Pages needing Human-GEM clone it
rather than vendoring 43 MB.

### 4.5 Legacy tutorials

Include **tutorials 1–5** only. State that these were part of the **RAVEN 1
paper** (Agren et al., 2013); the code has been updated to run with current
RAVEN, but **no further changes** have been made to the exercises.

> Tutorial 6 (de novo reconstruction of *Streptomyces coelicolor* from
> MetaCyc + KEGG) is **not** included; it is a RAVEN 2.0 showcase, not a RAVEN 1
> legacy tutorial.

### 4.6 API reference

Generated from source, organised so each function is shown for both languages.

- **Python (raven-toolbox)**: should look and feel like cobrapy's autoapi, e.g.
  <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html> and a
  function page like
  <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/flux_analysis/parsimonious/index.html#cobra.flux_analysis.parsimonious.pfba>.
- **MATLAB**: functions organised **by subfolder** (RAVEN's modular
  categories: `reconstruction`, `manipulation`, `analysis`, …).

- **Entry of a function.** Below the summary are up to three lines: the counterpart in the other language (with the difference in the result, or the reason why there is none), the guide pages, and the source file at the commit from which the page is generated. The guide pages are those whose table *Functions* names the function. A function that no such table names gets at most four pages that use it. The lines are the same in every state of the switch, because an entry has no state for both languages.
- **Find a function.** `docs/find-a-function.md` is generated with the entries and replaces the page "MATLAB vs Python". It has four tables: functions in both languages, in MATLAB only, in Python only, and the names of RAVEN 2 that changed. A field above them filters all four; without JavaScript the page shows the full tables. The pairs that do not follow from the names, the cobrapy counterparts and the reasons for functions without a counterpart are in `scripts/curated_pairs.yml`, and the names of RAVEN 2 are in `scripts/former_names.yml`. The build stops when a name in these files does not match the source.

### 4.7 Navigation, footer, links and citations

- **Root toctree.** Installation, Guide, API reference, Migration, Citations, Parameter tuning, Release notes, Maintenance. The navbar label of `migrate.md` is "Migration".
- **Guide index.** The purpose, then the table of pages, then notes (example data). It carries no admonition about the release state and no statement about pages that do not exist. The text on executed examples and on the cobrapy badge is on their own pages, in the *Data and examples* group of the guide with the example data. The YAML format is listed with the API reference.
- **Footer.** One line on every page: the lab link (`https://www.kerkhovenlab.eu`) with its mark `docs/_static/lab-favicon.svg`, and a link to the sibling site (gecko-docs) with its icon. The footer holds nothing else; source, licence, DOI, help and citations stay on one page each.
- **Links to the sibling site.** Through the intersphinx inventory of gecko-docs. `conf.py` adds the inventory only when it can be fetched; a site that is not reachable leaves a note in the log and does not fail the strict build.
- **Citations.** `references.md` holds the papers and a short paragraph on citation: the Python package raven-toolbox with its version, and RAVEN 3 with the RAVEN 2.0 paper.
- **Troubleshooting.** The form is the warning admonition at the end of a page. A row or item carries the error identifier where the function raises one (`RAVEN:badInput`), so a search for the identifier finds the page. There is no page of common errors.
- **Layout CSS.** raven-docs and gecko-docs have the same layout: a top menu, the list of pages at the left (248 px), the headings of the page at the right (208 px), and a column of 896 px for tables and code, in which text is 640 px wide.

## 5. Conventions

- **Examples in two languages.** In the source, a pair of examples is a `sphinx-design` tab set with the labels "MATLAB" and "Python", MATLAB first. `docs/_ext/site_language.py` builds it as two named blocks. Tab sets with other labels, such as the install tabs, stay tabs and follow the language.
- **Text for one language.** A fact that holds for one language stays in the shared text and names the language ("In MATLAB, ..."). `:::{difference} SUMMARY` explains a difference that needs more than a sentence. `:::{matlab} SENTENCE` and `:::{python} SENTENCE` hold a part of a page that exists in one language; the sentence tells the reader of the other language what to use.
- **Names in two languages.** In text, the Python name follows the MATLAB name as "`name` (Python `name`)", in which only the name of the chosen language is shown after a choice. In a table cell or another bracket the form is `name` / `name`, which is shown as one name in the same way. A list of names has one bracket with the same number of names, "`a`, `b` and `c` (Python `a`, `b` and `c`)". A longer note is written as "(Python: ...)" or "(MATLAB: ...)" and is hidden when the other language is chosen, so the sentence is complete without it.
- **Pages for one language.** `language_pages` in `docs/conf.py` lists them, and `language_guides` names the page for both languages on the same subject. Their header shows the name of the language in place of the switch. On the API pages and the installation pages of one toolbox, the switch links to the page of the other language.
- **cobrapy indicator.** Functions that resolve to cobrapy (not RAVEN) are
  marked with a consistent icon/badge and link out to the cobrapy docs.
- **Naming.** MATLAB `camelCase` ↔ Python `snake_case`; the two are paired by
  normalised name in the API generator. The Python package is **raven-toolbox**.
- **Citations / attribution.** Neutral; no AI-authorship attribution anywhere.
- **Unit strings.** One form per quantity across the site: a growth rate is written `h-1`.

## 6. Open questions

*(To be resolved with the maintainer; record answers here and fold the decisions
into the relevant section above.)*

- **Custom domain**: whether to serve under a project domain in addition to the
  default Read the Docs URL (optional).
- **Link check.** `docs-build.yml` does not fail on the link check yet; the
  state of the external links was not known when the check was added.
- **Migration page labels.** The links to the migration pages are labelled with
  section numbers of an earlier single-page version (`§7`, `§9`). The targets are
  correct; the labels are not.

## 7. Decisions log

*(Append decisions here as they are made.)*

- Build stack: Sphinx + MyST + PyData theme; API pages generated by
  `scripts/gen_api_pages.py`.
- Source via git submodules: RAVEN tracks `develop`, **raven-toolbox tracks
  `develop`**, hanpo-GEM tracks `main`.
- The Python package is named **raven-toolbox**.
- Function help reformatted to NumPy-style docstrings (renders as tables).
- API reference is cobrapy-style, generated from source, paired by name.
- **Tutorial 6 is excluded**; legacy tutorials are 1–5 (RAVEN 1 paper).
- **Both languages are shown until the reader chooses one**, and the choice holds across the site.
- **MATLAB↔Python mapping table:** auto-generated pairs + hand-curated cobrapy
  alternatives.
- **Always pull all remotes (superproject + submodules) before starting work.**
- **Look & feel:** layout "direction B", a navy hero homepage with a
  left **sidebar** (dense, sectioned, nested), prominent search, and a segmented
  MATLAB/Python switch in the hero. Palette **navy** (the values were replaced by the
  entry on the docs-site standard below). Logo: the **RAVEN raven silhouette only** (no wordmark),
  white on the navy header/hero; navy version as favicon.
- **User guide:** a cobrapy-style set of short task pages, both languages on one
  page, replacing the earlier plan of protocol-only content. 13
  pages written; the numbering is stable and pages are appended, not renumbered.
- **Examples are executed in CI, in both languages**, and the two tabs are
  compared to each other. The examples run on GLPK; Gurobi-only examples
  are marked and skipped where no licence is configured.
- **The ftINIT page is a full Human-GEM walkthrough but is not re-executed** by
  the build: preparation takes ~2 hours and 159 MB. It states the versions its
  numbers came from.
- **Versioning:** versioned per release via Read the Docs' native version
  management (tag `raven-docs` releases and activate them in the RTD project;
  RTD shows the version selector). Not mike/gh-pages.
- **docs-site standard:** the site follows the shared standard. The brand colour
  is `#1A4888` in light mode and `#7FB2EC` in dark mode, the values in
  `custom.css`, set as `--site-accent`, from which `--pst-color-primary` and
  `--pst-color-link` follow. The logo is the wordmark. The header shows it in
  white in both modes, because the header is dark. Logos and the favicon are in `docs/_static` only. The scripts are shared
  with the other sites. The guide page titles keep their numbers; the standard
  does not require them.
- **Warnings are errors:** Read the Docs and CI build with `-W`. Links to the
  explicit targets of the migration pages are written `[text](#label)`; the form
  `page.md#label` resolves heading slugs only. The example data page and two
  parameter-tuning studies, which were listed in no toctree, are in the
  navigation: the data page under *Start* of the guide, the INIT solver
  benchmark under the ftINIT studies and the sampling study under a new *Flux
  sampling* group.
- **Broken links and code owner:** `.github/workflows/link-issue.yml` checks the external links every Wednesday and keeps one open issue labelled `broken-links` with the broken ones; it closes the issue when none is broken. `.github/CODEOWNERS` names `@edkerk` as the owner of the repository, who is asked to review every pull request.
- **Rules for every session:** `CLAUDE.md` holds the baseline rules of the `craft` plugin, `.claude/settings.json` enables the `craft` and `docs-site` plugins and turns on the hooks in `.githooks`, and `.github/workflows/repo-hygiene.yml` runs `.github/scripts/repo_hygiene.py` on every pull request. They refuse a tool author, trailer, mention, branch name or pull request footer.
- **Lipid conversion page:** `docs/guide/lipids.md` documents `slimer`, `unslimer` and the lipid config as a task page with code tabs. It explains the pooled (restrictive) and SLIME (permissive) formulations of the SLIMEr paper and the yeast-GEM issue about them (SysBioChalmers/yeast-GEM#289), says that the conversion is written for yeast-GEM and works for other models that have a lipid config, and runs on yeast-GEM with the profile `docs/data/lipid-profile.yml`.
- **Landing page, navigation and footer.** The home page has the sections of §4.1 and no paper, citation, licence or source code text; `references.md` holds the papers, the citation paragraph and the licence. Installation is at the root of the sidebar, the navbar label is "Migration", the guide index follows the order of §4.7, and the footer holds the lab link and the sibling site. Links to gecko-docs go through its intersphinx inventory, which a missing site does not turn into a build failure. The Troubleshooting form (admonition) and the "Purpose" column of the function tables are kept.
- **Site style (2026-12-22).** The text is set in STIX Two Text; menus, tables and the function entries are set in Source Sans 3, and code in Inconsolata. The fonts are stored in `docs/_static/fonts`. The header is `#14335E` in light mode and `#132A4A` in dark mode with white text. Links and the current entry are `#1A4888` (dark mode `#7FB2EC`), and strings in code have the colour of the other site. All other text is black or grey, and warnings have an amber line and a triangle. A linked function name is a link in the code font; code without a link has no colour and no box. Tables have three rules and columns that follow their content. A long line of code continues on the next line with an arrow in the margin, and a printed table scrolls. An output block that follows a code block has the label "Output". The banner is one line. The header has the search field, the colour mode and the two repositories by name. Between 960 and 1079 px of window width it leaves out the repositories, because the menu takes the room. The footer shows the icon of the other site in white in dark mode. `custom.css` is the same in raven-docs and gecko-docs except for the block of project colours and the workflow diagrams, which gecko-docs adds, and `docs/_ext/site_style.py` is the same in both.
- **Switch between MATLAB and Python (2026-12-22).** The header has one button with the names MATLAB and Python. Both names are highlighted when the page shows both languages, and a click changes from both to MATLAB, to Python and to both again. Both are shown until the reader chooses. After a choice, the example in the other language is one closed line below the shown example, and a name written as "`name` (Python `name`)" is shown as one name. `docs/_static/language-sync.js` stores the choice in `localStorage` under `docs-language`, so it holds on the next pages, in other browser tabs and on later visits; `?lang=matlab`, `?lang=python` or `?lang=both` in an address shows a page in that language and does not change the stored choice. This replaces the tabs at each example.
- **Find a function (2026-12-22).** One page lists every function name of both toolboxes, the cobrapy counterparts and the names of RAVEN 2 that changed. The address of the page "MATLAB vs Python" redirects to it. The details of the RAVEN 2 names stay on "Structure, removals and renames".
- **Concepts page and reconstruction page (2026-12-22).** *What is a genome-scale model?* (`docs/guide/genome-scale-models.md`) is the first page of the guide. It explains a reaction, the network and FBA with `smallYeast`, ends with a first growth rate, and leaves the theory to Orth et al. (2010). *Reconstruct a model for a new organism* (`docs/guide/reconstruction.md`) is the first page of the group Reconstruction. It has nine steps, each with a line that says what to check and a link to the page on that step. Its examples are one continuous run in both languages, from two proteomes to a saved model that grows, on the 53 reactions of `smallYeast`. The *H. polymorpha* protocol stays the published case at full scale.
