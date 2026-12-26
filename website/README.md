# Build the documentation

From the repository root, use a Python 3.13 virtual environment and run:

```sh
python -m pip install -r website/requirements.txt
python docs_en/check_pl006.py
python website/build.py
python -m http.server 8000 --bind 127.0.0.1 --directory site
```

Open [the local preview](http://127.0.0.1:8000/). Rebuild after editing. The build stages the English and Russian Markdown, CDDL and JSON files in a temporary directory. Edit the original files in `docs_en`, `docs_ru`, `specs_en` and `specs_ru`. The two landing pages live in `website`.

The [workflow](../.github/workflows/docs.yml) validates pull requests. A push to main or a manual run on main publishes the checked site to [GitHub Pages](https://berbunda.github.io/stpt-protocol/). Set the Pages source to GitHub Actions. The live site tracks main. PL011 requires separate revision-pinned references.

## Identifier guide

Edit both `identifiers*.md` templates and the short English and Russian labels in `identifiers.txt`. The build adds anchors to staged copies only. It checks label coverage, matching languages, links to every listed item and rendered internal destinations.

The program lives in another repository. The first line of `program-lines.txt` pins its published commit. Subsequent lines pair each roadmap code with the source line in `docs/ROADMAP.md`. When updating this snapshot, verify the published file path, revision, line numbers and tier names together. Update the revision shown in both templates.
