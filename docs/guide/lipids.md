# Pooled and SLIME lipid models

A genome-scale model can describe lipid metabolism in two ways. In a **SLIME model**, every combination of acyl chains is a separate metabolite, and pseudoreactions connect the measured lipid classes and acyl chains to the biomass. In a **pooled model**, each lipid class is one metabolite, and acyl-CoA and fatty acid pools stand for the chains. The sections below explain the two formulations and convert a model from one to the other and back.

The conversion was written for yeast-GEM, whose published model is a SLIME model, and the examples below use yeast-GEM. The functions are not specific to yeast. They read what is specific to a model (lipid classes, acyl chains, the ids of the pseudoreactions) from a configuration file, so a model of another organism can use them when it has such a file. [Using it for another model](#using-it-for-another-model) lists what that file contains.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `unslimer` | `unslimer` | convert a SLIME model into a pooled model and return the lipid config |
| `slimer` | `slimer` | convert a pooled model into a SLIME model |
| `setLipidComposition` | `set_lipid_composition` | set the lipid composition of a pooled model from the abundances of a condition |
| `chainBalance` | `chain_balance` | compare the chains that the chain abundances supply with those the class abundances need |
| `balanceChainAbundance` | `balance_chain_abundance` | scale the chain abundances of a condition to the chains the class abundances need |
| `chainFractions` | `composition.chain_fractions` | molar fraction of each chain in a condition |
| `readLipidConfig`, `writeLipidConfig` | `read_config`, `write_config` | read and write the `lipids:` section of a `config.yml` and its tables |
| `readLipidProfile` | `read_profile`, `write_profile` | read the names that `unslimer` looks for in a SLIME model; Python also writes them |
| no equivalent | `validate_config` | check a lipid config against a pooled model |

## The two formulations

The SLIME formalism (Split Lipids Into Measurable Entities) is described in the [lipid curation](../protocol/lipid-curation.md) step of the protocol. The SLIMEr paper ([Sánchez et al., 2019, BMC Systems Biology 13:4](https://doi.org/10.1186/s12918-018-0673-8)) describes two earlier ways to represent lipids in a model and adds a third. In a permissive representation, any species can form a lipid class, and the acyl chains are not constrained. In a restrictive representation, every lipid class has the same distribution of acyl chains; the pooled model is of this type. The SLIME model constrains the total of each lipid class and the total of each chain, and the model chooses the species within these totals.

| Property | SLIME model | Pooled model |
|---|---|---|
| Lipid species | one metabolite per class and chain combination, for example `phosphatidylcholine (16:0, 18:1)` | one metabolite per class, with generic acyl chains (`R` in the formula) |
| Acyl-CoA and fatty acids | one metabolite per chain | one pooled metabolite per compartment, formed from the chains at their molar ratio by a pooling reaction |
| Lipid reactions | one reaction per chain combination, from the chain balance of the reaction | one reaction per reaction of the lipid metabolism |
| Biomass | backbone and chain pseudoreactions that merge into the lipid pseudometabolite, with class abundances (backbone) and chain abundances in g per gDW | a lipid pseudoreaction with one term per class, in mmol per gDW, computed from the class and chain abundances |
| yeast-GEM 9.1.0 | 4,102 reactions, 2,748 metabolites | 2,554 reactions, 2,113 metabolites |

The pooled model is the smaller one and the one to use as a template for another organism. The [yeast-GEM issue 289](https://github.com/SysBioChalmers/yeast-GEM/issues/289) states the reason: the SLIME reactions are a nuisance when yeast-GEM is the template model for a model with different acyl chains, and a representation without chain-specific reactions is simpler. The conversion from a SLIME model to a pooled model is the direction that the issue asks for. The other direction rebuilds the SLIME layer from the pooled model and its lipid config, so that a pooled model can be used where the flexibility of SLIMEr is wanted.

## Converting a SLIME model into a pooled model

`unslimer` replaces each chain-specific lipid species by the metabolite of its class, the acyl-CoA and fatty acid chains by pool metabolites, and merges the chain-specific reactions that become identical. It removes the SLIME pseudoreactions and rewrites the lipid pseudoreaction for the pooled classes. It also returns the lipid config that `slimer` needs to expand the pooled model again.

What `unslimer` looks for in the SLIME model is the profile: the ids of the pseudoreactions, the names of the chains in the model and the lipid classes that stay chain-specific. The profile of yeast-GEM is [`lipid-profile.yml`](../data/lipid-profile.yml), the `lipid_conversion:` section of a `config.yml`. It leaves out the sphingolipids, the long-chain bases and some sterol esters, which stay chain-specific. The SLIME reactions of the sphingolipids and the long-chain bases carry no flux in yeast-GEM, and their curation is still open.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
slime = readYAMLmodel('yeast-GEM.yml');
fprintf('%d reactions, %d metabolites\n', numel(slime.rxns), numel(slime.mets));

profile = readLipidProfile('lipid-profile.yml');
[pooled, config] = unslimer(slime, profile, 'REF', 'verbose', false);
fprintf('%d reactions, %d metabolites\n', numel(pooled.rxns), numel(pooled.mets));
fprintf('%d classes, %d chains, %d species\n', numel(config.classes), ...
    numel(config.chains), numel(config.species));

sol = solveLP(slime);
fprintf('growth of the SLIME model:  %.4f /h\n', sol.f);
sol = solveLP(pooled);
fprintf('growth of the pooled model: %.4f /h\n', sol.f);
```

```text
4102 reactions, 2748 metabolites
2554 reactions, 2113 metabolites
30 classes, 4 chains, 700 species
growth of the SLIME model:  0.0809 /h
growth of the pooled model: 0.0809 /h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model
from raven_toolbox.lipids import read_profile, unslimer

slime = read_yaml_model("yeast-GEM.yml")
print(len(slime.reactions), "reactions,", len(slime.metabolites), "metabolites")

pooled = slime.copy()
profile = read_profile("lipid-profile.yml")
config = unslimer(pooled, profile, condition="REF", log=lambda *_: None)
print(len(pooled.reactions), "reactions,", len(pooled.metabolites), "metabolites")
print(len(config.classes), "classes,", len(config.chains), "chains,",
      len(config.species), "species")

print(f"growth of the SLIME model:  {slime.slim_optimize():.4f} /h")
print(f"growth of the pooled model: {pooled.slim_optimize():.4f} /h")
```

```text
4102 reactions, 2748 metabolites
2554 reactions, 2113 metabolites
30 classes, 4 chains, 700 species
growth of the SLIME model:  0.0809 /h
growth of the pooled model: 0.0809 /h
```
:::
::::

MATLAB returns the pooled model as a new struct, and Python converts the model in place, so the example copies the model first. `unslimer` takes the abundances of the SLIME model as the condition `REF`, which is the name of the first column of the abundance tables.

`unslimer` is meant to be run once, to derive the pooled model and the config from a SLIME model. Converting its result back with `slimer` gives the SLIME model only where the chain balance and the exceptions table decide every expansion. When a SLIME model has reactions that the balance cannot tell apart and that no exception covers, reactions with different names can become one pooled reaction, and `unslimer` stops with an error that lists them.

## The lipid config

The config describes what is specific to a model. It is the `lipids:` section of a `config.yml` plus tables beside it, and `writeLipidConfig` (Python `write_config`) writes both. A `config.yml` that already has other sections keeps them.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
writeLipidConfig(config, 'config.yml');
files = dir('lipids/*.tsv');
fprintf('%s\n', strjoin({files.name}, ', '));
```

```text
chain_abundance.tsv, class_abundance.tsv, classes.tsv, exceptions.tsv, reactions.tsv, species.tsv, unexpanded.tsv
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import os
from raven_toolbox.lipids import write_config

write_config(config, "config.yml")
print(", ".join(sorted(os.listdir("lipids"))))
```

```text
chain_abundance.tsv, class_abundance.tsv, classes.tsv, exceptions.tsv, reactions.tsv, species.tsv, unexpanded.tsv
```
:::
::::

| File | Content |
|---|---|
| `config.yml` | the ids of the pseudoreactions and their metabolites (`slime_layer`), the chains with the ids of their metabolites, the pooling reactions and the default condition |
| `classes.tsv` | one row per lipid class: the number of acyl positions, how species are named, the formula with `R` for each acyl chain, and the ids of the backbone and biomass metabolites |
| `species.tsv` | one row per chain-specific species: its class, compartment, chains and the pooled metabolite it belongs to |
| `reactions.tsv` | one row per chain-specific reaction: the pooled reaction, its chains, and the id, name and gene rule to give it; `participants` lists the chains of each lipid and pool metabolite |
| `exceptions.tsv` | the reactions that the chain balance alone cannot expand, and how to expand them |
| `unexpanded.tsv` | the class metabolites that keep their pooled form |
| `class_abundance.tsv`, `chain_abundance.tsv` | the abundance of each class and each chain in g/gDW, one column per condition |

The columns of `reactions.tsv` and `exceptions.tsv` are what make a conversion reproducible. `slimer` balances the acyl chains of each reaction, so most reactions need no entry. A reaction for which several expansions balance is listed in `exceptions.tsv` with the one to keep, and an unlisted ambiguity stops `slimer` with an error. The option `ambiguity` with the value `first` takes the first expansion instead. The `participants` column ties a row to the expansion with those chains, so the order of the rows does not change which expansion gets which id, name and gene rule.

A toy config shows the structure. It has two lyso classes with one acyl chain and a diacyl class with two, and two chains:

```text
classes.tsv                                   chain_abundance.tsv
class    positions  name_style  formula       chain   REF
lyso A   1          single      C3R           16:0    0.5
lyso B   1          single      C3R           18:1    0.5
diacyl   2          positional  C4R2
```

`diacyl` expands into `16:0;18:1`, `18:1;16:0`, `16:0;16:0` and `18:1;18:1`, the four ordered combinations of its two chains, and each of these is a row of `species.tsv`. `lyso A` and `lyso B` expand into one species per chain.

## Setting a composition and rebuilding the SLIME model

`slimer` expands the pooled model into a SLIME model for one condition, and `setLipidComposition` (Python `set_lipid_composition`) sets the lipid pseudoreaction and the pooling reactions of a pooled model for a condition without expanding it. A new lipidomics dataset is a new column in the two abundance tables.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
rebuilt = slimer(pooled, config, 'REF', 'verbose', false);
fprintf('%d reactions, %d metabolites\n', numel(rebuilt.rxns), numel(rebuilt.mets));
sol = solveLP(rebuilt);
fprintf('growth: %.4f /h\n', sol.f);
```

```text
3975 reactions, 2724 metabolites
growth: 0.0809 /h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.lipids import slimer

rebuilt = pooled.copy()
slimer(rebuilt, config, "REF", log=lambda *_: None)
print(len(rebuilt.reactions), "reactions,", len(rebuilt.metabolites), "metabolites")
print(f"growth: {rebuilt.slim_optimize():.4f} /h")
```

```text
3975 reactions, 2724 metabolites
growth: 0.0809 /h
```
:::
::::

The rebuilt model has 127 reactions fewer than the published one. These are the SLIME reactions and backbone transports of the classes that the profile leaves out, which `unslimer` removes with the SLIME layer and `slimer` does not rebuild. The growth rate is the same, and the coefficients of the reactions that both models have agree within 1e-3, except four phosphatidylcholine split reactions (`r_3990`, `r_3991`, `r_3994`, `r_3995`) whose backbone coefficient is 0.016 below the mass of the species in the published model. The atomic masses are the current ones, as in the biomass functions.

## Chain and class abundances must agree

The class abundances fix how many lipid species the biomass needs, and each species carries one or more chains. The chain abundances fix how many chains are supplied. The two come from one lipidomics dataset, and the SLIME model can only grow when they agree within a few tenths of a percent. When a condition scales the classes and the chains separately, they stop agreeing and the SLIME model does not grow, while the pooled model does.

`slimer` prints the difference of the chains supplied from those needed and warns when it is larger than 0.5 %. `chainBalance` (Python `chain_balance`) returns both numbers in mmol per gDW. `balanceChainAbundance` (Python `balance_chain_abundance`) multiplies all chain abundances of a condition by one factor so that they match, which keeps the distribution over the chains as measured and changes only the total.

The example adds a condition in which phosphatidylcholine is 1.5 times its reference value:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
for t = {'classAbundance', 'chainAbundance'}
    rows = config.(t{1})(strcmp({config.(t{1}).condition}, 'REF'));
    for i = 1:numel(rows)
        rows(i).condition = 'HIGH';
        if strcmp(rows(i).key, 'phosphatidylcholine')
            rows(i).value = 1.5 * rows(i).value;
        end
    end
    config.(t{1}) = [config.(t{1}), rows];
end

[supply, demand] = chainBalance(config, 'HIGH');
fprintf('before: %+.2f%%\n', 100 * (supply / demand - 1));
[config, factor] = balanceChainAbundance(config, 'HIGH');
[supply, demand] = chainBalance(config, 'HIGH');
fprintf('factor %.4f, after: %+.2f%%\n', factor, 100 * (supply / demand - 1));

high = slimer(pooled, config, 'HIGH', 'verbose', false);
sol = solveLP(high);
fprintf('growth: %.4f /h\n', sol.f);
```

```text
before: -17.27%
factor 1.2088, after: +0.00%
growth: 0.0795 /h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.lipids import balance_chain_abundance, chain_balance

for table in (config.class_abundance, config.chain_abundance):
    for values in table.values():
        values["HIGH"] = values["REF"]
config.class_abundance["phosphatidylcholine"]["HIGH"] *= 1.5

supply, demand = chain_balance(config, "HIGH")
print(f"before: {supply / demand - 1:+.2%}")
factor = balance_chain_abundance(config, "HIGH")
supply, demand = chain_balance(config, "HIGH")
print(f"factor {factor:.4f}, after: {supply / demand - 1:+.2%}")

high = pooled.copy()
slimer(high, config, "HIGH", log=lambda *_: None)
print(f"growth: {high.slim_optimize():.4f} /h")
```

```text
before: -17.27%
factor 1.2088, after: +0.00%
growth: 0.0795 /h
```
:::
::::

## Using it for another model

The conversion in the direction pooled to SLIME needs a lipid config of the model. In the other direction `unslimer` derives the config, which makes it the way to start for a model that already has a SLIME layer. For a model without one, the config is written by hand, with these parts:

- **Chains.** The label of each acyl chain (`16:0`), its formula, and the ids of its acyl-CoA and fatty acid metabolites in the model.
- **Pools.** The pooled acyl-CoA and fatty acid metabolites per compartment and the reactions that form them.
- **Classes.** Each lipid class with its generic formula (`R` for each acyl chain), its number of acyl positions and its biomass metabolite.
- **SLIME layer.** The ids of the backbone and chain pseudoreactions, their exchange reactions and metabolites, and the lipid pseudometabolite.
- **Abundances.** The class abundances and the chain abundances of at least one condition.

`validate_config` (Python) checks a config against a pooled model before the conversion. The first use of this conversion is yeast-GEM, and its config is the reference for the format.

:::{admonition} Troubleshooting
:class: warning

- `unslimer` stops because the model lacks a part of the SLIME layer (`unslimer:missingLayer` in MATLAB, a `KeyError` with the missing id in Python). The model lacks a backbone, chain pseudoreaction, exchange reaction or metabolite that the profile names. The profile describes a different model version, or the model is already pooled.
- `unslimer` stops at an unknown chain (`unslimer:unknownChain` in MATLAB, a `KeyError` in Python). The profile has no `chain_names` entry for a chain label found in the model. Add the label to the profile.
- `unslimer` stops because names differ (`unslimer:namesDiffer` in MATLAB, an `UnslimerError` in Python). Several reactions become identical after the conversion but carry different names, as the three cardiolipin phospholipase reactions do when the config has no exceptions. Keep them apart in `exceptions.tsv`.
- `slimer` reports an ambiguous expansion. The balance and the config leave more than one assignment of chains to a reaction. Add the reaction to `exceptions.tsv`, or pass `ambiguity` set to `first` to take the first expansion in a fixed order.
- The pooled model grows and the rebuilt SLIME model does not. The chain abundances supply and demand different amounts of acyl chains. `slimer` warns when the difference exceeds 0.5 %, and the section above shows how to rescale the chain abundances.
- A rebuild of a model that `unslimer` produced differs from the published SLIME model in reaction ids. `unslimer` is meant to be run once and is not reproducible in every detail, so keep its output as the new starting point.
:::

## See also

- [Biomass composition and annotation](biomass.md): the biomass composition that the class and chain abundances feed.
- [Curation of lipid reactions](../protocol/lipid-curation.md): curating the lipid pathways of a model.
