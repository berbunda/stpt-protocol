"""Build the bilingual identifier guide and link to individual source rows."""
from collections import defaultdict
from pathlib import Path
import re

HERE = Path(__file__).parent


def read(path):
    return path.read_text(encoding="utf-8")


def program_rows():
    revision, *rows = read(HERE / "program-lines.txt").splitlines()
    base = f"https://github.com/berbunda/stpt/blob/{revision}/docs/ROADMAP.md?plain=1"
    return {code: f"{base}#L{line}" for code, line in map(str.split, rows)}


def table(rows, ru):
    head = "| Код | Значение |" if ru else "| Code | Meaning |"
    return "\n".join([head, "| --- | --- |", *(f"| {code} | {label} |" for code, label in rows)])


def generate(root, ru):
    suffix = "-RU" if ru else ""
    docs, specs = ("docs_ru", "specs_ru") if ru else ("docs_en", "specs_en")
    labels = {}
    for row in read(HERE / "identifiers.txt").splitlines():
        code, english, russian = row.split(" | ")
        if code in labels or not english or not russian:
            raise ValueError(row)
        labels[code] = russian if ru else english

    targets = {}

    def add_anchors(folder, name, pattern):
        path = root / folder / (name + suffix + ".md")

        def anchor(match):
            code = match[1]
            if code in targets:
                raise ValueError(f"Duplicate identifier {code}")
            targets[code] = f"{path.relative_to(root).as_posix()}#{code}"
            return f'<a id="{code}" href="#{code}">{code}</a>'

        path.write_text(re.sub(pattern, anchor, read(path), flags=re.M), encoding="utf-8")

    add_anchors(docs, "RELEASE_CRITERIA", r"(?<=^\| )([WA]\d+)(?= \|)")
    add_anchors(docs, "GATES", r"(?<=^- )(G\d+)\b")
    add_anchors(specs, "CONFORMANCE", r"(?<=^\| )([A-Z]\d\d)(?= \|)")
    if targets.keys() != labels.keys():
        raise ValueError(f"Check identifier translations: {targets.keys() ^ labels.keys()}")

    def link(code, prefix=""):
        return f"[{code}]({prefix}{targets[code]})"

    # Preserve the source line links and the PL006 checker input.
    index = root / docs / ("PL006_INDEX" + suffix + ".md")
    rows = read(index).splitlines()
    for i, row in enumerate(rows):
        if row.startswith("| ["):
            cells = row.split("|")
            number = re.match(r" \[(\d+)\]", cells[1])[1]
            cells[1] = f' <span id="L{number}"></span>' + cells[1].lstrip()
            cells[4] = " " + " ".join(link(c, "../") for c in cells[4].split()) + " "
            rows[i] = "|".join(cells)
    index.write_text("\n".join(rows) + "\n", encoding="utf-8")

    roadmap = read(root / docs / ("ROADMAP" + suffix + ".md"))
    tiers = dict(re.findall(r"^# \d+\s+\S+ (P[A-Z]) — (.+)$", roadmap, re.M))
    add_anchors(docs, "ROADMAP", r"(?<=^- \[[ x]\] )(P[A-Z]\d{3})\b")
    targets.update(program_rows())

    def roadmap_table(track, titles):
        groups = defaultdict(list)
        for code in sorted(targets):
            if re.fullmatch(track + r"[A-Z]\d{3}", code):
                groups[code[:2]].append(link(code))
        head = "| Этап | Пункты |" if ru else "| Tier | Items |"
        rows = [head, "| --- | --- |"]
        for tier, codes in groups.items():
            rows.append(f"| **{tier}** · {titles[tier]} | {' · '.join(codes)} |")
        return "\n".join(rows)

    sections = {
        "protocol": roadmap_table("P", tiers),
        "program": roadmap_table("R", dict(zip(
            ("R" + c for c in "ABCDEFGHIJK"),
            ("Основы", "Транспорт", "Терминал", "Сессия", "Передача файлов",
             "Файлы Клиента", "Перенаправление портов", "Аудит", "Аутентификация",
             "Усиление защиты", "Пакеты и развёртывание") if ru else
            ("Foundation", "Transport", "Terminal", "Session", "File transfer",
             "Client files", "Port forwarding", "Audit", "Authentication",
             "Hardening", "Packaging and deployment")))),
    }
    topics = {
        "T": ("Transport and trust", "Транспорт и доверие"),
        "W": ("Framing and errors", "Кадры и ошибки"),
        "A": ("Authentication and permissions", "Аутентификация и права"),
        "S": ("Terminal and Session", "Терминал и Сессия"),
        "F": ("File transfer", "Передача файлов"),
        "P": ("Client file access", "Доступ к файлам Клиента"),
        "R": ("Port forwarding", "Перенаправление портов"),
        "H": ("Audit, history and limits", "Аудит, история и лимиты"),
    }
    groups = []
    for prefix, (english, russian) in topics.items():
        rows = [(link(c), labels[c]) for c in labels if len(c) == 3 and c.startswith(prefix)]
        groups.append(f"### {prefix} · {russian if ru else english}\n\n" + table(rows, ru))
    sections["tests"] = "\n\n".join(groups)
    for key, pattern in (("release", r"[WA]\d"), ("gates", r"G\d+")):
        sections[key] = table([(link(c), labels[c]) for c in labels if re.fullmatch(pattern, c)], ru)

    name = "identifiers-ru.md" if ru else "identifiers.md"
    guide = read(HERE / name).format(**sections)
    missing = [code for code in targets if link(code) not in guide]
    if missing:
        raise ValueError(f"{name} has no links for {missing}")
    (root / name).write_text(guide, encoding="utf-8")
    return set(targets)
