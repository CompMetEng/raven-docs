<!-- run-examples: skip-file -->

# Update the example data

The example files of the guide are copies in `docs/data/` of the raven-docs repository, and the pages load them with a short path. [Example data](../data/README.md) lists the files for readers. This page is for the maintainers of the site.

The documentation build does not run the commands below.

## Refresh the copies

The four files from the tutorials of RAVEN are deliberate duplicates and do not follow the `RAVEN` submodule automatically. After a submodule bump that changes one of them, refresh the copies and run the examples again:

```bash
cp "RAVEN/tutorials/data/models/smallYeast.yml" docs/data/smallYeast.yml
cp "RAVEN/tutorials/data/empty.xml" docs/data/empty.xml
cp "RAVEN/tutorials/data/models/smallYeastBad.yml" docs/data/smallYeastBad.yml
cp "RAVEN/tutorials/data/omics/expression.txt" docs/data/expression.txt
python scripts/run_examples.py
```

The files are never edited in place. A change is made upstream and copied again, because a local change makes the numbers of the guide unreproducible for a reader who takes the model from RAVEN.

## Change the pinned yeast-GEM release

A change of the pinned tag is deliberate, and it changes every number that the guide prints from the model. Bump the tag, download both files again and regenerate the affected output blocks in one commit:

```bash
YEAST_GEM=v9.1.0   # the release the guide currently documents
curl -sSL -o docs/data/yeast-GEM.yml "https://raw.githubusercontent.com/SysBioChalmers/yeast-GEM/${YEAST_GEM}/model/yeast-GEM.yml"
curl -sSL -o docs/data/yeast-GEM.xml "https://raw.githubusercontent.com/SysBioChalmers/yeast-GEM/${YEAST_GEM}/model/yeast-GEM.xml"
python scripts/run_examples.py --update
```

## Regenerate the template proteome

`hanpo.faa` is copied unchanged from the `hanpo-GEM` submodule (`data/genomes/hanpo.faa`). `sce-template.faa` holds the sequences of the genes of `smallYeast.yml`, extracted from `data/genomes/sce.faa` of the same submodule. A BLAST against 61 subjects keeps the example of [Reconstruction from homology](../guide/homology.md) at about fifteen seconds per language, and a template protein that no reaction uses cannot contribute to the draft.

`sce-template.faa` is regenerated after a change to `smallYeast.yml`:

```bash
python - <<'PY'
from pathlib import Path
from raven_toolbox.io import read_yaml_model
ids = {g.id for g in read_yaml_model("docs/data/smallYeast.yml").genes}
out, keep = [], False
for line in Path("hanpo-GEM/data/genomes/sce.faa").read_text().splitlines():
    if line.startswith(">"):
        keep = line[1:].strip().split()[0] in ids
    if keep:
        out.append(line)
Path("docs/data/sce-template.faa").write_text("\n".join(out) + "\n")
PY
python scripts/run_examples.py docs/guide/homology.md --update
```
