# Saving to GitHub and simulating

## Saving to GitHub

The model is tracked and distributed through a GitHub repository. Add metadata to the model structure before saving it:

```matlab
model.annotation.defaultLB    = -1000;
model.annotation.defaultUB    = +1000;
model.annotation.taxonomy     = 'taxonomy/460523';
model.annotation.givenName    = '<your given name>';
model.annotation.familyName   = '<your family name>';
model.annotation.email        = '<your email address>';
model.annotation.organization = '<your organisation>';
model.id                      = 'hanpo';
model.name                    = 'Hansenula polymorpha-GEM';
```

Every significant curation should be committed to the repository. hanpo-GEM provides a helper function to standardise this:

```matlab
newCommit(model);
```

`newCommit` is run from the `code/` folder and writes the XML, YAML and text files of the model to `model/`, and Git shows the differences between versions. It stops with an error on the branch `main`, so work on another branch. `newCommit` calls a function `git`, which neither RAVEN nor hanpo-GEM contains. This call writes the same files without it:

```matlab
exportForGit(model, 'hanpo-GEM', '../model/', {'txt', 'xml', 'yml'}, false, false);
```

After several curations, the current state is designated as a numbered release. A release also holds the MAT and XLSX files, which `exportForGit` writes when `'mat'` and `'xlsx'` are added to the list of formats. Commits and releases become public when they are pushed to the online repository.

hanpo-GEM follows a standardised layout. `model/` holds the latest model in several formats, and `code/` and `data/` contain everything needed to regenerate the model and to run analyses.

## Performing simulations

After gap-filling, the draft model can simulate biomass production. Set biomass formation as the objective, run FBA with `solveLP` and show the active fluxes with `printFluxes`:

```matlab
model = setParam(model, 'obj', 'r_4041', 1);
sol = solveLP(model, 1);
printFluxes(model, sol.x, false);
```

Constrain the model with measured uptake or excretion rates when they are available, by setting the bounds of the relevant exchange reactions. The model can then be evaluated against experimental data from the literature, and the result shows where further development is needed.

The next page is [Manual curation](manual-curation.md).
