"""Reproduce the PL003 grammar checks. Run the Rust PK002 tests separately."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SPECS = Path(__file__).resolve().parents[1] / "specs_en"
SCHEMA = SPECS / "stpt.cddl"
args = sys.argv[1:]
candidate = "--candidate" in args
if candidate:
    args.remove("--candidate")
if len(args) > 1:
    sys.exit("usage: check_pl003.py [path-to-cddl] [--candidate]")
CLI = args[0] if args else "cddl"
source = "vectors-1-candidate.json" if candidate else "vectors.json"
VECTORS = json.loads((SPECS / source).read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def payload(row):
    frame = bytes.fromhex(row["frame_hex"])
    width = 1 << (frame[0] >> 6)
    size = int.from_bytes(frame[:width], "big") & ((1 << (8 * width - 2)) - 1)
    check(size == len(frame) - width and size > 0, "frame length")
    return frame[width:]


def allocations():
    text = SCHEMA.read_text(encoding="utf-8")
    roots = text.split("message = ", 1)[1].split("\n\n", 1)[0].split("/")
    names = {name.strip().upper().replace("-", "_") for name in roots}
    rows = VECTORS["messages"]
    check(len(names) == len(roots) == len(rows) == 40, "message count")
    check(names == {r["name"] for r in rows}, "message names")
    expected = {}
    for cap, start, count in [(0, 1, 8), (0, 24, 8), (1, 0x4000, 8),
                              (2, 0x4010, 8), (3, 0x4018, 3), (4, 0x4020, 3),
                              (5, 0x4030, 1), (6, 0x4040, 1)]:
        expected.update(dict.fromkeys(range(start, start + count), cap))
    check(expected == {r["type"]: r["capability"] for r in rows}, "allocations")
    variants = {
        "channel-open": ["terminal-open", "files-open", "client-access-open",
                         "forward-rule-open", "forward-flow-open"],
        "request-result": ["request-failure", "simple-result", "session-list-result", "history-result"],
    }
    for row in rows:
        name = row["name"].lower().replace("_", "-")
        for rule in variants.get(name, [name]):
            match = re.search(rf"^{rule} = \[(0x[0-9a-f]+|[0-9]+),", text, re.M)
            check(match and int(match[1], 0) == row["type"], rule)
    version = 1 if candidate else 0xFF000001
    check(VECTORS["wire_version"] == version, "wire version")
    hello = {row["name"]: row["body"]["0"] for row in rows
             if row["name"] in ("CLIENT_HELLO", "SERVER_HELLO")}
    check(hello["CLIENT_HELLO"] == [0x0A0A0A0A, version], "version offer")
    check(hello["SERVER_HELLO"] == version, "version selection")
    for digit in range(16):
        grease = 0x0A + 16 * digit
        check(grease * 0x101 not in expected.values(), "capability GREASE")
        check(grease * 0x1010101 != VECTORS["wire_version"], "version GREASE")


def probes():
    sid = "50" + "00" * 16
    digest = "5820" + "00" * 32
    # Complete CBOR payloads, excluding the QUIC length.
    valid = [
        "8202a2001aff00000103820004",  # Ignore method 0 alongside 4.
        "8201a200810101a601a20001010102a200010101030104a40001010102010383010203050106f5",
        "8203a3000101f60bf6", "8203a3000101" + sid + "02a2011818021850",
        "8203a10002", "8203a4000301" + sid + "02010301",
        "8203a5000301" + sid + "020103020400", "8203a4000301" + sid + "02010303",
        "8203a4000301" + sid + "02010304",  # Scoped refusal.
        "8203a30004010102828201447f00000101", "8203a30004010203828201440000000000",
        "8203a200040103", "8203a200050104", "8203a30005010402828203616101",
        "82181da40001010002818201616103f4", "82181da3000101000280",
        "82181ba10101", "82181ba2000003f6",
        "82194001a4000001010282008141610784020101" + digest,
        "82194001a50000010202830161438161610500078100",
        "82194001a400000107028200814161038200814162",
        "82194004a4000001010201038101", "82194006a3000101010200",
        "82194019a10006", "82194019a40004020103000401", "82194019a200050201",
        "8219401aa10000", "8219401aa200000280", "8219401aa200000301",
        "8219401aa200000440", "8219401aa10001", "82194020a10001",
        "82194021a10001", "8207a200410101f6",
    ]
    invalid = [
        "8202a2001aff00000103820403", "8202a20000038104",
        "8201a200810101a106f4", "8201a200810101a104a400010118410201038101",
        "8203a3000101f60701", "8203a3000101" + sid + "036178",
        "8203a3000101" + sid + "02a300617801010201",
        "8203a4000301" + sid + "02010302", "8203a5000301" + sid + "020103030400",
        "8203a200040101", "8203a200040102", "8203a20005011b4000000000000000",
        "82181ba200000101", "82181aa10008", "821819a201000201",
        "82194001a4000001010282008141610784020100" + digest,
        "82194001a300000102028200814161", "82194001a300000107028200814161",
        "82194004a4000001010201038100", "82194006a3000101000200",
        "82194019a3000402010300", "8219401aa200010440", "8219401aa3000003010440",
        "82194021a2000101828201440102030401", "82194022a10040",
    ]
    # Syntactic method-5 examples only. Reuse the SPKI and signature lengths
    # without claiming that the proof or the dummy certificate verifies.
    proof = next(payload(r) for r in VECTORS["messages"] if r["name"] == "AUTH_REQUEST")
    check(proof.startswith(bytes.fromhex("8204a40004")), "PK002 method 4")
    cert = "8204a50005" + proof[5:].hex() + "05"
    valid.append(cert + "814100")
    invalid.extend([cert + "80", cert + "85" + "4100" * 5,
                    "8204a50004" + proof[5:].hex() + "04f6"])
    # Limits on the shared chunk, metadata size versus transfer size, and history.
    valid.extend(["82194022a10059f000" + "00" * 61440,
                  "82194002a30000010002a20001011bffffffffffffffff",
                  "82194005a30000011b1fffffffffffffff024100",
                  "82181da400010100029840" + "82016161" * 64 + "03f4"])
    invalid.extend(["82194022a10059f001" + "00" * 61441,
                    "82194002a30000010002a10001",
                    "82194005a30000011b2000000000000000024100",
                    "82181da400010100029841" + "82016161" * 65 + "03f4"])
    # Section 13.2 plus the first unknown error code.
    for code in range(13):
        (valid if code in (0, 2, 6, 7, 9, 11, 12) else invalid).append(f"82181da2000101{code:02x}")
    for hexes, expected in [(valid, True), (invalid, False)]:
        for encoded in hexes:
            yield encoded[:48], bytes.fromhex(encoded), expected


def run(directory):
    data = directory / "payload.cbor"
    failures = []

    def validate(label, content, expected=True, grammar=SCHEMA):
        data.write_bytes(content)
        result = subprocess.run([CLI, "--ci", "validate", "--cddl", grammar, "--cbor", data],
                                capture_output=True, timeout=20)
        if result.returncode != (0 if expected else 1) or (
                not expected and b"error validating" not in result.stderr + result.stdout):
            failures.append((label, result.returncode, result.stderr[:160]))

    for row in VECTORS["messages"]:
        validate(row["name"], payload(row))
    local = directory / "signed.cddl"
    local.write_text("root = auth-signed-data\n" + SCHEMA.read_text(encoding="utf-8"), encoding="utf-8")
    validate("auth-signed-data", bytes.fromhex(VECTORS["authentication"]["signed_cbor_hex"]), grammar=local)
    structural = set("non-map-body non-integer-key unknown-type empty-versions empty-terminal-data "
                     "short-session-id empty-file-data success-without-socket".split())
    contextual = set("unoffered-version file-offset-gap history-disabled cell-padding cell-count "
                     "ordinary-data-under-cover".split())
    raw = set("zero-length fin-in-prefix fin-in-payload trailing-item indefinite-map duplicate-key "
              "tag float undefined invalid-utf8".split())
    rows = VECTORS["rejections"]
    check(len(rows) == 24 and {r["case"] for r in rows} == raw | structural | contextual, "cases")
    for row in rows:
        case = row["case"]
        if case not in raw:
            validate(case, payload(row), case in contextual)
    cases = list(probes())
    for case in cases:
        validate(*case)
    check(not failures, failures)
    print(f"PASS: 40 messages, signing input, 8 structural rejects, 6 contextual matches, {len(cases)} probes")


if __name__ == "__main__":
    allocations()
    subprocess.run([CLI, "--ci", "compile-cddl", "--cddl", SCHEMA], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp))
