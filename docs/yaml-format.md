# YAML file format

Three tools produce and read the YAML format:

- cobrapy ([`cobra.io.{load,save}_yaml_model`](https://github.com/opencobra/cobrapy))
- raven-toolbox (`raven_toolbox.io.yaml.{read,write}_yaml_model`, [API](api/index.md))
- RAVEN MATLAB (`readYAMLmodel.m` and `writeYAMLmodel.m` in [`src/io`](https://github.com/CompMetEng/RAVEN/tree/develop/src/io) of the RAVEN repository)

Any of the three reads the same file. raven-toolbox and RAVEN MATLAB read all keys that the page describes, and cobrapy reads the core fields ([Tool interoperability](#tool-interoperability)). cobrapy defines the core shape, and the other two add extensions that leave that shape intact: RAVEN curation fields, MIRIAM cross-references in `annotation` and the GECKO `ec-*` sections.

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

Three rules apply to the layout:

1. The document is one ordered mapping (`!!omap`) at the root, and every nested mapping that keeps key order is also an `!!omap`. Each level is indented by two spaces.
2. Each metabolite, reaction and gene is one `- !!omap` element of a list, and every field inside it is written as `- key: value`. This is the shape of cobrapy, and the reader of RAVEN MATLAB depends on it.
3. Strings are unquoted by default. [Numbers, strings and quoting](#numbers-strings-and-quoting) lists the cases that need quotes.

---

## Keys

| Key | Required | Source | Notes |
|-----|----------|--------|-------|
| `metaData` | optional | RAVEN | Provenance: `id`, `name`, `version`, `date`, `taxonomy`, and optionally `givenName`, `familyName`, `authors`, `email`, `organization`, `note`, `sourceUrl`, `defaultLB` and `defaultUB`. cobrapy ignores it |
| `metabolites`, `reactions`, `genes` | yes | cobra core | Ordered lists of `- !!omap` entries; `genes: []` for a model without genes |
| `compartments` | yes | cobra core | `!!omap` of `<code>: <full name>` |
| `gecko_light` | optional | GECKO | Boolean. RAVEN and raven-toolbox write it at the top level, and the spelling `geckoLight` inside `metaData` is accepted on reading |
| `ec-rxns`, `ec-enzymes` | optional | GECKO | Tables per reaction and per enzyme |

cobrapy writes `id` and `name` at the root, and its root key `version` is the YAML version `1.2`. The RAVEN readers accept `id`, `name` and `version` in both places, and the RAVEN writers write the `metaData` form. raven-toolbox keeps `metaData` in `model.notes['metaData']` and lifts `id`, `name` and `version` to `model.id`, `model.name` and `model.notes['version']`. RAVEN MATLAB fills `model.id`, `model.name`, `model.version` and `model.annotation.*`. A `date` is kept in a round trip, and otherwise the writer uses the current date.

In each entry the cobra-core keys come first and the RAVEN extensions follow. On reading, cobrapy keeps the extensions on the object as attributes. The extensions are:

| Entry | Key | RAVEN field | Place in raven-toolbox | Form |
|---|---|---|---|---|
| metabolite | `annotation: smiles` | `metSmiles` | `annotation['smiles']` | list |
| metabolite | `inchis`, `deltaG`, `metFrom` | `inchis`, `metDeltaG`, `metFrom` | `notes`, under the same key | text, number, text |
| metabolite, reaction | `notes` | `metNotes`, `rxnNotes` | `notes['note']` | text |
| reaction | `subsystem` | `subSystems` | `subsystem` | list |
| reaction | `annotation: ec-code` | `eccodes` | `annotation['ec-code']` | list |
| reaction | `references`, `rxnFrom`, `deltaG`, `confidence_score` | `rxnReferences`, `rxnFrom`, `rxnDeltaG`, `rxnConfidenceScores` | `notes`, under the same key | text, text, number, number |
| gene | `protein` | `proteins` | `notes['protein']` | text |

Further rules for the entries:

- A reaction without metabolites has `metabolites: !!omap []`. `objective_coefficient` is written when it is not zero, and a gene without a name has no `name` key.
- raven-toolbox and RAVEN MATLAB also read the key `eccodes` of a reaction, which RAVEN 2 wrote, and `rxnNotes` as an alias of `notes`.
- `references` is one text value, and several references are separated by a semicolon. `readYAMLmodel` stops with an error at a YAML list under this key.
- A `notes` entry is a string or a mapping. cobrapy writes a mapping, and raven-toolbox writes one for notes without a RAVEN field, for example the base identifier that `merge_compartments` stores on a merged metabolite. raven-toolbox reads it back into `notes`. RAVEN shows it as text in `metNotes`, and a round trip through RAVEN YAML or a `.mat` file does not keep the mapping.
- The `annotation` block uses MIRIAM-style namespace keys. raven-toolbox stores each value as a list except `sbo`, which stays a string, and RAVEN MATLAB maps the block to `metMiriams`, `rxnMiriams` and `geneMiriams`. A single value is written inline and several values as a list, except that `smiles`, `ec-code` and `subsystem` are lists also for one value. Both readers accept `smiles` as a top-level field of a metabolite, and the writers use the annotation block. The key `sbo` holds the term that `assignSBOterms` or `add_sbo_terms` assigns.
- RAVEN MATLAB writes the annotation of a compartment, as an `annotation` entry after the compartment. raven-toolbox and cobrapy drop it, and they cannot read a file in which more than one compartment has it.
- Operators in `gene_reaction_rule` are written as lowercase `and` and `or` with a space on each side, which every reader accepts. Both readers also accept `&` and `|`. A bracket next to an operator needs no space, and `G1&G2` is one gene identifier. raven-toolbox reads the rule with the grammar of `parseGrRule` and also accepts `AND`, `OR`, `&&` and `||`, which RAVEN reads as part of a gene identifier.
- Enzyme-constrained models have the sections `gecko_light`, `ec-rxns` and `ec-enzymes`, which cobrapy ignores. RAVEN MATLAB maps them to `model.ec` and raven-toolbox to `raven_toolbox.io.ec_data.EcData`. The page [ecModel YAML format](https://gecko-docs.readthedocs.io/en/latest/guide/yaml-format.html) of the GECKO documentation describes them.

---

## Numbers, strings and quoting

Whole-number floats are written with an explicit `.0` (`1000.0`, `-1000.0`, `0.0`). Other floats are written with the fewest digits that read back as the same value, at most 17 (`-15.23`). `NaN` is `.nan`, and RAVEN MATLAB leaves out a key with the value `NaN`. `+Inf` and `-Inf` are `.inf` and `-.inf`.

The default string style is bare. raven-toolbox and RAVEN MATLAB apply the same rules and use double quotes when the value:

- is empty, has leading or trailing whitespace or contains a line break;
- starts with one of `#`, `,`, `[`, `]`, `{`, `}`, `&`, `*`, `!`, `|`, `>`, `'`, `"`, `%`, `@` or `` ` ``;
- is `-`, `?` or `:` alone, or starts with one of them followed by whitespace;
- contains `:` followed by whitespace or at the end of the value, or `#` after whitespace;
- would be read as a non-string: a YAML 1.1 boolean (`true`, `false`, `y`, `n`, `yes`, `no`, `on`, `off` in any case), `null`, `Null`, `NULL`, `~`, a number in any notation or a date in the form `YYYY-MM-DD`.

The characters `[`, `]`, `{` and `}` inside a value do not trigger quoting. In a double-quoted string, `\` and `"` are escaped, and other characters, including Unicode, are passed through. A name or note should not contain a line break, because the two writers write it in different forms.

A value in double quotes that contains double quotes is read with the outer pair removed and the inner quotes kept. RAVEN 2 ecModels carry the notes of some reactions in this form, and `read_yaml_model`, `readYAMLmodel` and `load_ec_model` of geckopy read it. When the strict parse fails, `read_yaml_model` also repairs `""text""`, `"a "b" c"` and `'it's'`, and reads them as `readYAMLmodel` does: `"text"`, `a "b" c` and `it's`. It does not repair a comment after the closing quote.

---

## Tool interoperability

| File written by (rows) and reader (columns) | cobrapy | raven-toolbox | RAVEN MATLAB |
|---|---|---|---|
| cobrapy (`save_yaml_model`) | full | full, and the model version becomes `1.2` (the YAML version that cobrapy writes at the root) | as raven-toolbox, and a `notes` mapping becomes text |
| raven-toolbox (`write_yaml_model`) | core, without the identifier and name of the model; RAVEN extras through attribute fall-through | full | full, and a `notes` mapping becomes text |
| RAVEN MATLAB (`writeYAMLmodel`) | core, without the identifier and name of the model; RAVEN extras through attribute fall-through | full, without the annotation of compartments | full |

"Full" means that every field is read back into its canonical position on the model object. "Core" means that only the fields known to cobrapy are read, and the extensions stay on the object as attributes (for example `reaction.confidence_score`, which is not written again on saving). A round trip through cobrapy therefore loses the `metaData` block and the Gibbs energies (`deltaG`). It keeps the EC numbers, SMILES and notes of a file in the current layout, and it drops them from a file in the layout of RAVEN 2, such as `yeast-GEM.yml`, because their keys in that layout are unknown to cobrapy. Round trips through raven-toolbox or RAVEN MATLAB keep the keys of the tables, with the exceptions of the table above.

In Python, a file that RAVEN MATLAB or raven-toolbox wrote is read with `read_yaml_model`. `load_yaml_model` of cobrapy keeps a `notes` text as a string, a charge as a float and a subsystem as a list, which its SBML writer does not accept. `write_sbml_model` then stops with an `AttributeError` at an entry with `notes`. Without `notes`, it writes every charge as 0 and leaves out the subsystems.

RAVEN and raven-toolbox write the same layout. It differs from the layout of cobrapy in number format and quoting.
