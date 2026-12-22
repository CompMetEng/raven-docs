# YAML file format

Three tools produce and read the YAML format:

- cobrapy ([`cobra.io.{load,save}_yaml_model`](https://github.com/opencobra/cobrapy))
- raven-toolbox (`raven_toolbox.io.yaml.{read,write}_yaml_model`, [API](api/index.md))
- RAVEN MATLAB (`readYAMLmodel.m` and `writeYAMLmodel.m` in [`src/io`](https://github.com/CompMetEng/RAVEN/tree/develop/src/io) of the RAVEN repository)

The same file can be read by any of the three. raven-toolbox and RAVEN MATLAB read all keys that the page describes, and cobrapy reads the core fields ([Tool interoperability](#tool-interoperability)). cobrapy defines the core shape. raven-toolbox and RAVEN MATLAB add namespaced extensions that leave the shape known to cobra intact: RAVEN curation fields, MIRIAM cross-references that the `annotation` of cobrapy already covers, and the GECKO `ec-*` sections.

---

## Overview

The example is the hexokinase reaction of yeast-GEM v9.1.0, as `write_yaml_model` writes it. Some keys of `metaData` and `annotation`, some metabolites and some genes are left out.

```yaml
!!omap
- metaData: !!omap
  - id: yeastGEM_v9.1.0
  - name: The Consensus Genome-Scale Metabolic Model of Yeast
  - version: 9.1.0
  - date: "2026-07-01"
  - taxonomy: taxonomy/559292
- metabolites:
  - !!omap
    - id: s_0434
    - name: ATP
    - compartment: c
    - charge: -4.0
    - formula: C10H12N5O13P3
    - annotation: !!omap
      - chebi: CHEBI:30616
      - kegg.compound: C00002
      - sbo: SBO:0000247
      - smiles:
        - C1=NC(=C2C(=N1)N(C=N2)C3C(C(C(O3)COP(=O)(O)OP(=O)(O)OP(=O)(O)O)O)O)N
    - deltaG: -564.41
  - !!omap
    - id: s_0794
    - name: H+
    - compartment: c
    - charge: 1.0
    - formula: H
    - annotation: !!omap
      - chebi: CHEBI:24636
      - kegg.compound: C00080
      - sbo: SBO:0000247
      - smiles:
        - "[H+]"
    - deltaG: 9.54
  # ... the other metabolites
- reactions:
  - !!omap
    - id: r_0534
    - name: hexokinase (D-glucose:ATP)
    - metabolites: !!omap
      - s_0394: 1.0
      - s_0434: -1.0
      - s_0563: -1.0
      - s_0568: 1.0
      - s_0794: 1.0
    - lower_bound: 0.0
    - upper_bound: 1000.0
    - gene_reaction_rule: YLR446W or YCL040W or YFR053C or YGL253W or YDR516C
    - subsystem:
      - Glycolysis / gluconeogenesis
    - annotation: !!omap
      - ec-code:
        - 2.7.1.1
        - 2.7.1.2
      - kegg.reaction: R00299
      - pubmed: "6394965"
      - sbo: SBO:0000176
    - deltaG: -15.23
    - confidence_score: 3.0
- genes:
  - !!omap
    - id: YCL040W
    - name: GLK1
    - annotation: !!omap
      - uniprot: P17709
  - !!omap
    - id: YGL253W
    - name: HXK2
    - annotation: !!omap
      - uniprot: P04807
  # ... the other genes
- compartments: !!omap
  - c: cytoplasm
```

The file [`yeast-GEM.yml`](data/yeast-GEM.yml) of that release has the older layout of RAVEN 2, which raven-toolbox and RAVEN MATLAB also read. [YAML I/O](raven3-migration/formats-and-reconstruction.md#yaml-io) lists the differences.

The examples of the single entries further down also show the optional keys. The values for `inchis`, `metFrom`, `references`, `rxnFrom`, `notes` and `protein`, and the ec sections, are illustrative.

Three structural rules apply to the field-by-field description:

1. The whole document is one ordered mapping (`!!omap`) at the root. Every nested mapping that preserves key order is also an `!!omap`: `metaData`, each metabolite, reaction and gene entry, `annotation`, `metabolites`, `compartments` and the ec sections. Each level is indented by two spaces.
2. Each metabolite, reaction and gene is one `- !!omap` element of a list. Inside the mapping, every field is written as `- key: value`. This is the native shape of cobrapy, and the reader of RAVEN MATLAB depends on it.
3. Strings are unquoted by default. Quotes appear when YAML would otherwise misparse the value: an empty string, a leading indicator character, `-`, `?` or `:` followed by whitespace, an embedded `: ` or ` #`, and values that read as `true`, `false`, `y`, `n`, `yes`, `no`, `on`, `off`, `null`, a number or a date. The section on numbers, strings and quoting lists the cases.

---

## Top-level layout

```
!!omap
- metaData: !!omap    # optional; RAVEN extension
- metabolites:        # required
- reactions:          # required
- genes:              # required (may be `genes: []`)
- compartments: !!omap # required
- gecko_light: <bool> # optional; GECKO extension
- ec-rxns:            # optional; GECKO extension
- ec-enzymes:         # optional; GECKO extension
```

| Key | Required | Source | Notes |
|-----|----------|--------|-------|
| `metaData` | optional | RAVEN | Provenance block with `id`, `name`, `version`, `date`, `taxonomy`, optionally `givenName`, `familyName`, `authors`, `email`, `organization`, `note` and `sourceUrl`, and `defaultLB` and `defaultUB`. cobrapy ignores the block, which has no semantics in the core model. |
| `metabolites` | yes | cobra core | Ordered list of `- !!omap` entries. |
| `reactions` | yes | cobra core | Ordered list of `- !!omap` entries. |
| `genes` | yes | cobra core | Ordered list; `genes: []` for a model without genes. |
| `compartments` | yes | cobra core | `!!omap` of `<code>: <full name>`. |
| `gecko_light` | optional | GECKO | Scalar boolean. RAVEN and raven-toolbox write it at the top level, and the spelling `geckoLight` inside `metaData` is accepted on reading. |
| `ec-rxns` | optional | GECKO | Table per reaction with *k*{sub}`cat`, source and enzymes. |
| `ec-enzymes` | optional | GECKO | Table per enzyme with MW, sequence and concentration. |

cobrapy writes `id` and `name` at the root level, and the root key `version` that it writes is the YAML version `1.2`. The RAVEN readers accept `id`, `name` and `version` in both placements, and the RAVEN writers write the `metaData` form.

---

## Metabolite entry

The field order has the cobra-core fields first and the RAVEN extensions after them:

```yaml
- !!omap
  - id: s_0434                            # required
  - name: ATP                             # cobra
  - compartment: c                        # cobra
  - charge: -4.0                          # cobra (number)
  - formula: C10H12N5O13P3                # cobra
  - annotation: !!omap                    # cobra (MIRIAM + smiles)
    - chebi:
      - CHEBI:15422
      - CHEBI:30616
    - kegg.compound: C00002
    - sbo: SBO:0000247
    - smiles:                             # always a list
      - C1=NC(=C2C(=N1)N(C=N2)C3C(C(C(O3)COP(=O)(O)OP(=O)(O)OP(=O)(O)O)O)O)N
  - inchis: InChI=1S/C10H16N5O13P3/...    # RAVEN extension
  - deltaG: -564.41                       # RAVEN extension
  - metFrom: KEGG                         # RAVEN extension
  - notes: free text                      # cobra key; text in RAVEN
```

The first six keys are the cobra-core block. cobrapy writes them too, and writes `notes` as a mapping before `annotation`. raven-toolbox and RAVEN MATLAB also write `inchis`, `deltaG`, `metFrom` and `notes` when those fields are populated. On reading, cobrapy keeps the RAVEN extensions on the metabolite as attributes (attribute fall-through). raven-toolbox captures them in `metabolite.notes` under their YAML name, and the text of `notes` under the key `note`. RAVEN MATLAB stores them in `model.inchis`, `model.metDeltaG`, `model.metFrom` and `model.metNotes`.

An annotation entry with several values is written as a YAML list (`chebi:` followed by several `-` items), and a single value is written inline (`kegg.compound: C00002`). SMILES strings are stored in the annotation block under the key `smiles`, which is a list also for one value. A `smiles` field at the top level of a metabolite entry is also accepted on reading.

---

## Reaction entry

```yaml
- !!omap
  - id: r_0534                                # required
  - name: hexokinase (D-glucose:ATP)          # cobra
  - metabolites: !!omap                       # cobra (sorted by met id)
    - s_0394: 1.0
    - s_0434: -1.0
    - s_0563: -1.0
    - s_0568: 1.0
    - s_0794: 1.0
  - lower_bound: 0.0                          # cobra (number)
  - upper_bound: 1000.0                       # cobra (number)
  - gene_reaction_rule: YGL253W or YCL040W    # cobra
  - objective_coefficient: 1.0                # cobra; omitted when 0
  - subsystem:                                # cobra key; a list in RAVEN
    - Glycolysis / gluconeogenesis
  - annotation: !!omap                        # cobra (MIRIAM + ec-code)
    - ec-code:                                # always a list
      - 2.7.1.1
      - 2.7.1.2
    - kegg.reaction: R00299
    - pubmed: "6394965"
    - sbo: SBO:0000176
  - references: PMID:6394965                  # RAVEN extension
  - rxnFrom: KEGG                             # RAVEN extension
  - deltaG: -15.23                            # RAVEN extension
  - confidence_score: 3.0                     # RAVEN extension
  - notes: "MetaNetX ID curated (PR #220)"    # cobra key; text in RAVEN
```

Some fields are conditional:

- `objective_coefficient` is written when it is not zero (cobrapy convention).
- The `metabolites` block is `!!omap []` (a flow-style empty omap) when the reaction has no metabolites, which keeps the file a valid YAML 1.2 document.
- `subsystem` is written as a list, also for one subsystem, and is left out when the reaction has none.
- EC numbers are written under the key `ec-code` of the `annotation` block, always as a list. raven-toolbox and RAVEN MATLAB also read the key `eccodes` of the reaction entry, which RAVEN 2 wrote.
- `references` is one text value, and several references are separated by a semicolon in that text. `readYAMLmodel` stops with an error at a YAML list under this key.

cobrapy and the writers of raven-toolbox and RAVEN MATLAB use the key `notes`. Some yeast-GEM files use `rxnNotes`, a legacy alias that both readers accept.

A `notes` entry is a string or a mapping. raven-toolbox writes a mapping for notes that have no RAVEN field, for example the base identifier that `merge_compartments` stores on each merged metabolite, with the free-text note under the key `note`. raven-toolbox reads such a mapping back into `notes`. RAVEN shows it in `metNotes`, and a round trip through RAVEN YAML or a `.mat` file does not retain it.

raven-toolbox reads `gene_reaction_rule` with the grammar of `parseGrRule` of RAVEN. The reader of RAVEN splits rules with `getGenesFromGrRules`, which needs a space on each side of a lowercase `and`, `or`, `&` or `|` unless the operator touches a bracket. `G1&G2` is therefore one gene identifier, and `G1 & G2` is two genes joined by `and`. A bracket next to an operator makes no difference, because `getGenesFromGrRules` inserts a space in `)and`, `and(`, `)or`, `or(`, `)&`, `&(`, `)|` and `|(`. raven-toolbox also accepts the spellings `AND`, `OR`, `&&` and `||`, which the reader of RAVEN leaves inside a gene identifier.

Bounds are written as floats with an explicit decimal point (`1000.0`, `-1000.0`), which matches the float representation of Python and the output of cobrapy.

---

## Gene entry

```yaml
- !!omap
  - id: YGL253W              # required
  - name: HXK2               # cobra; omitted when empty
  - annotation: !!omap       # cobra
    - uniprot: P04807
  - protein: P04807          # RAVEN extension
```

Empty names (`name: ''`) are not written, as in RAVEN MATLAB.

---

## Compartments

```yaml
- compartments: !!omap
  - c: cytoplasm
  - e: extracellular
  - m: mitochondrion
```

The block is an `!!omap` of `<short code>: <human-readable name>` pairs. RAVEN MATLAB also writes the MIRIAM annotation of a compartment, as an `annotation` entry after the compartment. raven-toolbox and cobrapy do not keep this annotation, and they cannot read a file in which more than one compartment has it.

---

## metaData (RAVEN extension)

```yaml
- metaData: !!omap
  - id: yeastGEM_v9.1.0
  - name: The Consensus Genome-Scale Metabolic Model of Yeast
  - version: 9.1.0
  - date: "2026-07-01"
  - defaultLB: -1000.0
  - defaultUB: 1000.0
  - givenName: Eduard
  - familyName: Kerkhoven
  - email: eduardk@chalmers.se
  - organization: Chalmers University of Technology
  - taxonomy: taxonomy/559292
  - note: Saccharomyces cerevisiae - strain S288C
  - sourceUrl: https://github.com/SysBioChalmers/yeast-GEM
```

The block holds provenance. cobrapy ignores it. raven-toolbox keeps the verbatim dictionary in `model.notes['metaData']` and lifts `id`, `name` and `version` to `model.id`, `model.name` and `model.notes['version']`, where the accessors of cobra find them. RAVEN MATLAB fills `model.id`, `model.name`, `model.version` and `model.annotation.*` from the same fields.

`date` is preserved across round trips when the model has it. Otherwise the writer fills in the current date as `YYYY-MM-DD`.

---

## GECKO sections

Enzyme-constrained models contain the EC layer in three additional top-level keys:

```yaml
- gecko_light: false        # true for the "light" formulation
- ec-rxns:
  - !!omap
    - id: r_0534_EXP_1
    - kcat: 25.3
    - source: brenda
    - eccodes: 2.7.1.1
    - enzymes: !!omap
      - P04807: 1.0
- ec-enzymes:
  - !!omap
    - genes: YGL253W
    - enzymes: P04807
    - mw: 53942.0
    - sequence: MVHLGPK...
```

The key `eccodes` of an ec reaction is written inline for one code and as a list for several codes. The keys `source`, `notes` and `eccodes` of an ec reaction and `mw`, `sequence` and `concs` of an enzyme are left out when they have no value.

The sections map to `model.ec` in RAVEN MATLAB and to `raven_toolbox.io.ec_data.EcData` (attached as `model.ec`) in raven-toolbox. cobrapy ignores them.

An ec reaction without enzymes is written with no `enzymes` entry, as GECKO 4 and geckopy 4.0.0b2 write it. GECKO and geckopy read a missing entry as a reaction without enzymes, and they read `- enzymes: !!omap` with nothing under the tag and `enzymes: !!omap []` in the same way.

An ecModel file records its format and its writer in `metaData`: `gecko_format` is `4`, and `generator` names the release that wrote the file. `loadEcModel` of GECKO and `load_ec_model` of geckopy raise an error for a format above 4. Both upgrade an ecModel whose protein usage and pool reactions run in the GECKO 3 direction, in memory and with a warning; the file stays as it is.

A value in double quotes that contains double quotes is read with the outer pair of quotes removed and the inner quotes kept. RAVEN 2 ecModels carry the notes of some reactions in this form, and `read_yaml_model` of raven-toolbox, `readYAMLmodel` of RAVEN and `load_ec_model` of geckopy read it.

The spelling `geckoLight` inside `metaData` is also accepted on reading.

---

## Annotations

The `annotation` block uses MIRIAM-style namespace keys. cobrapy treats the block as a free-form dictionary. raven-toolbox stores it in `cobra.Metabolite.annotation`, `Reaction.annotation` and `Gene.annotation`, with every value as a list except `sbo`, which stays a string. RAVEN MATLAB maps it to `model.metMiriams`, `rxnMiriams` and `geneMiriams`.

- A single value is written inline: `kegg.compound: C00002`. The exceptions are `smiles` and `ec-code`, which are lists also for one value.
- Several values are written as a YAML list:

  ```yaml
  - chebi:
    - CHEBI:15422
    - CHEBI:30616
  ```

- The `smiles` key in the `annotation` of a metabolite holds the SMILES string (convention of cobrapy). Both readers also accept `smiles` as a top-level field of a metabolite, and the writers use the annotation block.
- The `ec-code` key in the `annotation` of a reaction holds the EC numbers, which RAVEN MATLAB stores in `model.eccodes`.
- The `sbo` key holds the Systems Biology Ontology term that `assignSBOterms` or `add_sbo_terms` assigns.

---

## Numbers, strings and quoting

Floats with a whole-number value are written with an explicit `.0` (`1000.0`, `-1000.0`, `0.0`). Other floats are written with the fewest digits that read back as the same value, at most 17 (`-15.23`, `0.3333333333333333`). `NaN` is encoded as `.nan`, and RAVEN MATLAB leaves out a key with the value `NaN`. `+Inf` and `-Inf` are encoded as `.inf` and `-.inf` (YAML 1.2 conventions).

The default string style is bare, without quotes. raven-toolbox and RAVEN MATLAB apply the same rules and use the double-quoted style when the value:

- is empty;
- starts with one of `#`, `,`, `[`, `]`, `{`, `}`, `&`, `*`, `!`, `|`, `>`, `'`, `"`, `%`, `@` or `` ` ``;
- is `-`, `?` or `:` alone, or starts with one of them followed by whitespace;
- contains `:` followed by whitespace or at the end of the value, or `#` after whitespace;
- has leading or trailing whitespace or contains a line break;
- would be read as a non-string: `true` or `false` in lower, capitalised or upper case, `y`, `n`, `yes`, `no`, `on` or `off` in any case (the YAML 1.1 booleans), `null`, `Null`, `NULL`, `~`, an integer or float (including hexadecimal, octal, binary, `.inf` and `.nan` forms) or a date in the form `YYYY-MM-DD`.

The characters `[`, `]`, `{` and `}` inside a value do not trigger quoting.

In a double-quoted string, `\` and `"` are escaped. Other characters, including Unicode, are passed through. A name or note should not contain a line break, because raven-toolbox and RAVEN MATLAB write it in different forms.

The reader of raven-toolbox repairs three quoted shapes that are not valid YAML: `""text""`, a double-quoted scalar with an unescaped inner quote (`"a "b" c"`), and a single-quoted scalar with an inner apostrophe (`'it's'`). The values are `"text"`, `a "b" c` and `it's`, as `readYAMLmodel` reads them. The repair runs when the strict parse fails, and it does not repair a comment after the closing quote.

---

## Tool interoperability

| File written by (rows) and reader (columns) | cobrapy | raven-toolbox | RAVEN MATLAB |
|---|---|---|---|
| cobrapy (`save_yaml_model`) | full | full, and the model version becomes `1.2` (the YAML version that cobrapy writes at the root) | as raven-toolbox, and a `notes` mapping becomes text |
| raven-toolbox (`write_yaml_model`) | core, without the identifier and name of the model; RAVEN extras through attribute fall-through | full | full, and a `notes` mapping becomes text |
| RAVEN MATLAB (`writeYAMLmodel`) | core, without the identifier and name of the model; RAVEN extras through attribute fall-through | full, without the annotation of compartments | full |

"Full" means that every field is read back into its canonical position on the model object. "Core" means that the fields known to cobrapy are read, and the RAVEN extensions are ignored or kept on the object as attributes (for example `reaction.confidence_score`, which is not written again on saving). A round trip through cobrapy is therefore lossy for the RAVEN extensions and the `metaData` block: only the core fields survive `load_yaml_model` followed by `save_yaml_model`. Round trips through raven-toolbox or RAVEN MATLAB keep the keys of metabolites, reactions and genes that the page describes, with the exceptions in the table.

In Python, a file that RAVEN MATLAB or raven-toolbox wrote is read with `read_yaml_model`. `load_yaml_model` of cobrapy keeps a `notes` text as a string, a charge as a float and a subsystem as a list, which its SBML writer does not accept. `write_sbml_model` then stops with an `AttributeError` at an entry with `notes`. Without `notes`, it writes every charge as 0 and leaves out the subsystems.

Neither writer reproduces the default layout of `ruamel` in cobrapy byte for byte (number format, quoting style, line folding). RAVEN and raven-toolbox share a layout with each other. The shared layout follows the structure of a cobrapy file and differs from it in details such as number format and quoting. The [reconciliation record of raven-gecko-parity](https://github.com/CompMetEng/raven-gecko-parity/blob/develop/docs/yaml-reconciliation.md) gives the reason and the one scenario (`yaml_roundtrip_smallyeast`) that continuously checks that the two writers agree.

---

## Round-trip content counts

`yeast-GEM.yml` (2748 metabolites, 4102 reactions, 1143 genes) is loaded and written again through raven-toolbox or RAVEN MATLAB. Every documented piece of content is preserved:

| Count | After round trip |
|---|---|
| metabolites | 2748 / 2748 |
| reactions | 4102 / 4102 |
| genes | 1143 / 1143 |
| reactions with EC numbers | 2411 |
| reactions with deltaG | 3984 |
| metabolites with deltaG | 2696 |
| metabolites with SMILES | 1788 |
| reactions with notes | 1443 |

A round trip through cobrapy gives 2748 / 4102 / 1143 for the first three rows and drops the Gibbs energies (`deltaG`). It keeps the EC numbers, SMILES and notes of a file in the current layout. It drops them from a file in the layout of RAVEN 2, such as `yeast-GEM.yml`, because their keys in that layout are unknown to cobrapy.
