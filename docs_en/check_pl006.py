"""Generate or check the PL006 source-to-evidence index. Python 3.10+."""
import argparse
import hashlib
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent
SPECS = DOCS.parent / "specs_en"
INDEX = DOCS / "PL006_INDEX.md"

# Section, PK003 probes, inspection paths relative to stpt/src.
# Each inspection uses the source clause as its oracle, including conditions
# outside the sampled PK003 exercise.
ROUTES = """
0.1 0.2 | T08 W02 H05 | control wire
5 11.1 | T07 | hello pl006
6.1 | T01 S04 | quic
6.2 6.7 | T01 T02 T03 | tls quic
6.3 6.4 6.5 | T03 | tls client quic
6.6 | T09 T10 | destination config cli
9.7 | T04 T05 | destination trust rotation
7.1 7.2 7.3 7.4 | W01 W02 | cbor wire
8.1 8.2 10.1 | T06 W05 | quic server client
8.3 | W03 | channel_open server
8.4 | W04 | requests control
9.1 9.2 9.3 | T04 | identity trust client
9.4 9.5 | T04 T05 | rotation tls trust
9.6 | A04 | pki tls
10.2 | T06 T07 T08 | hello server client
10.3 | W01 | wire hello
11.2 11.4 11.5 | T07 T08 W01 | hello control pl006_client pl006_server
12.1 12.4 | A01 A02 | auth authorized server
12.6 | A03 | authorized authorization_service
12.8 | A04 | pki auth authorized
13.1 | W03 W04 W05 | wire control server
13.4 | W02 H05 | wire server config
14.3 14.6 14.7 14.9 | S01 | terminal session client
15.2 15.5 | S02 S04 | session authorized
15.9 | S02 S03 S06 | session attachment
15.11 | S05 | buffer session_output
15.12 | S04 | client session pl006_client pl006_server
16.1 16.2 16.3 16.4 16.5 16.6 16.7 | F01 T08 | files file_protocol file_worker
16.8 16.9 | F02 F05 | file_worker file_storage_unix file_storage_windows
16.10 16.11 16.12 16.13 | F02 F03 | file_protocol file_worker file_client
16.14 16.15 16.16 16.17 | F04 F05 | file_resume file_checkpoint file_worker
16.18 16.19 16.20 | F01 F05 | file_protocol file_storage_windows file_storage_unix
17.1 17.2 17.3 | P01 P02 | consent permissions reverse
17.4 | P01 | session_local_linux session_local_windows session_registry
17.5 | T08 P01 | hello reverse
17.6 17.7 | P02 P03 | reverse permissions
17.8 17.9 17.10 | P04 | fuse_mount reverse permissions
18.1 18.2 18.3 | T08 R01 | forwarding hello
18.4 18.5 18.6 18.7 | R01 R02 | forwarding/runtime forwarding
18.8 18.9 | R01 R02 R03 | forwarding forwarding/runtime
19.1 19.2 19.3 | H01 | audit server
19.4 | H02 | audit session_output
19.5 | H02 H04 | history session
19.6 | H03 H04 | history control
PJ003 | S07 | terminal_filter terminal_restoration console
PJ004 | H05 | server connection_worker
PJ005 | S08 S09 | cover terminal
"""
MENTIONS = (
    'The key words "MUST"', '- Security requirements are stated with MUST',
    '- An implementation conforms to this specification only if',
    '- Ambiguous requirements cause insecure implementations',
)


def render(details):
    scenarios = (SPECS / "CONFORMANCE.md").read_text(encoding="utf-8")
    ids = set(re.findall(r"^\| ([A-Z]\d\d) \|", scenarios, re.M))
    routes = {}
    for route in ROUTES.strip().splitlines():
        sections, probes, modules = [s.split() for s in route.split("|")]
        if not set(probes) <= ids:
            raise ValueError(route)
        src = DOCS.parent.parent / "stpt" / "src"
        if src.is_dir():
            for module in modules:
                if not (src / (module + ".rs")).is_file():
                    raise ValueError(f"Missing inspection target {module}")
        for key in sections:
            if key in routes:
                raise ValueError(key)
            routes[key] = (" ".join(probes), ", ".join(m + ".rs" for m in modules))

    lines = (SPECS / "PROTOCOL.md").read_text(encoding="utf-8").splitlines()
    rows, source = [], []
    total = excluded = 0
    section = None
    for number, line in enumerate(lines, 1):
        if line.startswith(("# ", "## ")):
            pj = re.search(r"PJ00[345]", line)
            section = pj[0] if pj else line.split()[1]
        tokens = list(re.finditer(r"\bMUST(?: NOT)?\b", line))
        if not tokens:
            continue
        if line.startswith(MENTIONS):
            excluded += len(tokens)
            continue
        probes, modules = routes[section]
        source.append(line)
        for ordinal, token in enumerate(tokens, 1):
            total += 1
            if details:
                print(f"L{number}.{ordinal} §{section} {token[0]} | {probes} | {modules} | {line}")
        marks = " ".join("N" if t[0] == "MUST NOT" else "M" for t in tokens)
        rows.append(f"| [{number}](../specs_en/PROTOCOL.md#L{number}) | {section} | {marks} | {probes} | {modules} |")
    if excluded != 8:
        raise ValueError("Review the exclusions for terminology and conformance")
    digest = hashlib.sha256("\n".join(source).encode()).hexdigest()
    header = [
        "# PL006 mandatory requirement index", "",
        f"{total} mandatory keyword occurrences on {len(rows)} lines. Excluded {excluded} metalinguistic mentions.",
        "Read each row left to right. M means MUST and N means MUST NOT. Use L followed by the line number and a one-based ordinal, for example L63.1.",
        "Use the full clause and its conditions for each applicable role. See the [inspection procedure and results](PL006_REVIEW.md).",
        "Routes identify evidence to inspect. They do not assign a passing verdict.", "",
        f"SHA-256 of indexed lines joined by LF without a trailing newline `{digest}`.", "",
        "| Source line | Section | Ordered marks | PK003 | Inspection under stpt/src |",
        "|---|---|---|---|---|",
    ]
    return "\n".join(header + rows) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh after reviewing changes")
    parser.add_argument("--details", action="store_true", help="print one record per occurrence")
    args = parser.parse_args()
    if args.details:
        sys.stdout.reconfigure(encoding="utf-8")
    output = render(args.details)
    if args.write:
        INDEX.write_text(output, encoding="utf-8")
    elif INDEX.read_text(encoding="utf-8") != output:
        raise SystemExit("PL006 index differs. Review the clauses and routes before --write.")
    print(output.splitlines()[2])
