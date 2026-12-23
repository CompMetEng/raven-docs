# What is a genome-scale model?

<!-- docs-site: concept-page -->

Cellular metabolism is a network of hundreds to thousands of reactions and metabolites. A genome-scale metabolic model (GEM) is a mathematical description of that network, in which the reactions are linked to the genes of the organism. The model of baker's yeast that this guide uses, yeast-GEM 9.1.0, has 4102 reactions, 2748 metabolites and 1143 genes.

The sections below take a small model apart and end with a first growth rate. The small model is `smallYeast`, the central carbon metabolism of yeast with 53 reactions.

## One reaction

A model is a list of reactions such as this one, in which alcohol dehydrogenase converts acetaldehyde into ethanol or ethanol into acetaldehyde:

```{raw} html
<svg class="gem-reaction" viewBox="0 0 640 160" role="img" aria-label="The reaction ADH1 converts acetaldehyde and NADH into ethanol and NAD⁺, in both directions. Three genes are linked to it." style="display:block;width:100%;max-width:640px;height:auto;margin:1rem 0;font-family:'Source Sans 3',sans-serif">
<defs><marker id="gem-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
<path d="M180 108H455" fill="none" stroke="currentColor" stroke-width="2" marker-start="url(#gem-arrow)" marker-end="url(#gem-arrow)"/>
<path d="M318 44V96" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="4 4"/>
<g font-size="16" fill="currentColor" text-anchor="middle">
<text x="318" y="32">YGL256W or YMR303C or YOL086C</text>
<text x="90" y="104">acetaldehyde</text><text x="90" y="126">+ NADH</text>
<text x="548" y="104">ethanol</text><text x="548" y="126">+ NAD⁺</text>
<text x="318" y="134" font-weight="700">ADH1</text>
</g></svg>
```

| Part | In this reaction | Meaning |
|---|---|---|
| Stoichiometry | acetaldehyde −1, NADH −1, ethanol +1, NAD⁺ +1 | the amounts consumed (negative) and produced (positive) |
| Bounds | −1000 to 1000 | the lowest and the highest flux; a negative lower bound makes the reaction reversible |
| Gene rule | `YGL256W or YMR303C or YOL086C` | the genes of the enzyme; `or` joins isozymes, and `and` joins the subunits of a complex |

The flux is the rate of a reaction, in mmol per gram of dry cell mass per hour (mmol/gDW/h).

## From reactions to a network

Reactions are connected through the metabolites that they share. The stoichiometric matrix holds these connections, with one row per metabolite and one column per reaction. This part of the matrix of `smallYeast` has the uptake of glucose and the first two steps of glycolysis:

| | `glcIN` | `HXK` | `PGI` |
|---|---:|---:|---:|
| glucose | 1 | −1 | 0 |
| glucose 6-phosphate | 0 | 1 | −1 |
| fructose 6-phosphate | 0 | 0 | 1 |
| ATP | 0 | −1 | 0 |
| ADP | 0 | 1 | 0 |

Three kinds of reactions make the network a model of a cell:

- **Metabolic and transport reactions** convert metabolites and move them between compartments, such as the cytosol and the mitochondrion.
- **Exchange reactions** let a metabolite enter or leave the model. `glcIN` is one of them. The open uptake reactions define the growth medium.
- **The biomass reaction** consumes precursors, such as amino acids and nucleotides, in the proportions in which they occur in the cell. It is scaled so that its flux is the growth rate, in h-1.

## From a network to a prediction

Flux balance analysis (FBA) calculates fluxes under two assumptions. The cell is in steady state, so each metabolite is produced as fast as it is consumed. The cell also reaches the highest value of an objective, for growth the flux of the biomass reaction. The bounds limit what is possible, and most of all the bounds on the uptake reactions.

The example limits the uptake of glucose to 1 mmol/gDW/h, leaves oxygen unlimited and asks for the highest growth rate. It needs an installed toolbox ([Installation](../installation/index.md)) and the file [`smallYeast.yml`](../data/smallYeast.yml) in the current folder.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = readYAMLmodel('smallYeast.yml');
model = setParam(model, 'ub', {'glcIN', 'o2IN'}, [1 1000]);
model = setParam(model, 'obj', 'biomassOUT', 1);

sol = solveLP(model);
fprintf('growth rate: %.4f h-1\n', sol.f);
```

```text
growth rate: 0.1222 h-1
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model

model = read_yaml_model("smallYeast.yml")
model.reactions.get_by_id("glcIN").upper_bound = 1
model.reactions.get_by_id("o2IN").upper_bound = 1000
model.objective = "biomassOUT"

print(f"growth rate: {model.slim_optimize():.4f} h-1")
```

```text
growth rate: 0.1222 h-1
```
:::
::::

A growth rate of 0.1222 h-1 is a doubling time of 5.7 hours (ln 2 / 0.1222). It is the highest growth rate that this network allows with the chosen glucose uptake. With an uptake of 2 mmol/gDW/h the result is 0.2443 h-1, so the number follows from the limit. It describes a real culture only when the limit is a measured uptake rate.

## Questions for a model

| Question | Page |
|---|---|
| How fast can the organism grow on a medium, and what does it excrete? | [Simulating growth with FBA](fba.md), [Growth media and conditions](media.md) |
| Which genes are essential? | [Deletions and essentiality](deletions.md) |
| Which fluxes are determined by the model, and which are free? | [Flux variability and alternative optima](fva.md) |
| Which reactions are active in one tissue or cell line? | [Context-specific models with ftINIT](init.md) |
| Which changes increase the production of a compound? | [Engineering targets](engineering.md) |

FBA uses no kinetic parameters, so it gives no metabolite concentrations, and it does not include the regulation of enzymes and genes ([Orth et al., 2010](https://doi.org/10.1038/nbt.1614)).

## Origin of a model

[yeast-GEM](https://github.com/SysBioChalmers/yeast-GEM) and [Human-GEM](https://github.com/SysBioChalmers/Human-GEM) are curated models in public repositories, and [Reading and writing models](io.md) describes how to load such files. For an organism without a model, a draft is made from its protein sequences and then corrected: [Reconstruct a model for a new organism](reconstruction.md) shows the steps.

## See also

- [Getting started](getting-started.md): loading the same model and inspecting its reactions, metabolites and genes.
- [Model structure and identifiers](model-structure.md): where each part of a model is stored in MATLAB and in Python.
- [Orth et al., 2010, *What is flux balance analysis?*](https://doi.org/10.1038/nbt.1614): an introduction to the theory in four pages.
