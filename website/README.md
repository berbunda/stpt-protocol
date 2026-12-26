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

The first line of `program-items.txt` pins the published program commit. Each following line is a unique roadmap ID. When refreshing the list, compare the anchors in `docs_en/ROADMAP.md` and `docs_ru/ROADMAP-RU.md` at that revision. GitHub renders anchor names in lowercase. Verify both languages and update the RL descriptions in both templates.
