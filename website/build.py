"""Prepare the public Markdown tree and build the Pages artifact."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from check import check
from guide import generate

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/berbunda/stpt-protocol/blob/main/"


def stage(target):
    shutil.copyfile(ROOT / "website/identifiers.css", target / "identifiers.css")
    for name in ("index.md", "ru.md"):
        text = (ROOT / "website" / name).read_text(encoding="utf-8")
        (target / name).write_text(text.replace("](../", "]("), encoding="utf-8")
    for folder in ("docs_en", "docs_ru", "specs_en", "specs_ru"):
        (target / folder).mkdir()
        for path in (ROOT / folder).iterdir():
            out = target / folder / path.name
            if path.suffix in {".json", ".cddl"}:
                shutil.copyfile(path, out)
            elif path.suffix == ".md":
                text = path.read_text(encoding="utf-8")
                # Source line links and validation scripts need GitHub's file view.
                text = text.replace("../specs_en/PROTOCOL.md#L", GITHUB + "specs_en/PROTOCOL.md#L")
                text = re.sub(r"\]\((?:\.\./docs_en/)?(check_pl00[36]\.py)\)",
                              rf"]({GITHUB}docs_en/\1)", text)
                text = text.replace("](../website/", "](../")
                text = re.sub(r"\[([WA]\d)\]\(([^()]*RELEASE_CRITERIA(?:-RU)?\.md)\)",
                              r"[\1](\2#\1)", text)
                out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        source = Path(tmp) / "site-source"
        source.mkdir()
        stage(source)
        if generate(source, False) != generate(source, True):
            raise ValueError("English and Russian identifier sets differ")
        config = Path(tmp) / "zensical.toml"
        shutil.copyfile(ROOT / "zensical.toml", config)
        subprocess.run([sys.executable, "-m", "zensical", "build", "--clean",
                        "--config-file", str(config)], cwd=ROOT, check=True)
        check(Path(tmp) / 'site')
        shutil.copytree(Path(tmp) / "site", ROOT / "site", dirs_exist_ok=True)
