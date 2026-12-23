---
orphan: true
---

# Maintenance

This section is for the maintainers of the toolboxes. It describes how the files that the toolboxes download are built and published.

| Page | Content |
|---|---|
| [Update the KEGG assets](installation/updating-kegg-assets.md) | The build and the publication of the assets of a KEGG release |
| [Update the binary bundles](installation/updating-binaries.md) | The contents, publication and update of the bundles of BLAST+, DIAMOND and HMMER |
| [Update the example data](installation/updating-example-data.md) | The refresh of the copied example models, the pinned yeast-GEM release and the template proteome |

A release of RAVEN is made with three workflows on GitHub, which [Make a New Release](https://github.com/CompMetEng/RAVEN/blob/develop/.github/CONTRIBUTING.md#make-a-new-release) in the contributor guidelines of RAVEN describes. The branch `develop` of RAVEN has no `version.txt`, so `checkRaven` reports a checkout of it as `DEVELOPMENT`.

```{toctree}
:hidden:

installation/updating-kegg-assets
installation/updating-binaries
installation/updating-example-data
```
