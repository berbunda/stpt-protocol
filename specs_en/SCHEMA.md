# STPT payload validation (PK001)

[stpt.cddl](stpt.cddl) describes the draft-114 message set for wire version `0xFF000001`. [PROTOCOL.md](PROTOCOL.md) defines receiver behavior, including the scope of each failure. The first rule, `message`, covers 40 assigned types. It consumes one CBOR payload. The separate `auth-signed-data` rule describes the local signing input in §12.3.

## Receiver sequence

1. Decode the QUIC length (§7.2). Reject zero and check the receiver limit before buffering. Require exactly that many payload bytes and one complete item. Check the original bytes for §7.4 restrictions, including definite lengths, unique keys, valid UTF-8, permitted CBOR types and nesting limits. Decoding to a dictionary can erase duplicates. Senders must encode deterministically.
2. Check `envelope`, then dispatch by type, stream, direction, phase and negotiated capabilities (§§8, 11). An unknown or inactive message type closes the Connection. An unsupported kind in an otherwise valid CHANNEL_OPEN receives CHANNEL_REJECTED. Check the kind and active service before dispatching its parameters.
3. Check the selected structure. A cut (`^ =>`) commits a matching key to its value rule. The empty type `forbidden` has no legal value. An optional field of this type must be absent. A trailing wildcard accepts only remaining extension entries. A validator must preserve negative integer keys and distinguish boolean keys from integers. Unknown entries still undergo §7.4 checks.
4. Apply the operation and state checks below before effects. A failed match against the complete union alone cannot determine a receiver's response. Follow specific refusals and limits before the default in §0.2.

## Rules requiring context

| Section | Check outside the message union |
|---|---|
| §§5, 10–11, 13 | Validate the Client offer map as `offer-map` first. Ignore unknown, reserved, GREASE and individually unsupported or malformed offers. Check recognized parameters independently against `capabilities`. Require distinct forwarding modes and capability 2 for 3. Enforce version preference, advertised methods including 4, valid selection, dependencies and non-increasing maxima. Enforce the default limit before an announcement. |
| §12 | Check the selected method, Account and grant. Match SPKI OID, canonical DER, key and signature sizes as a pair. For method 5 check the chain, total DER limit, leaf binding, validity, revocation and principal. Rebuild the deterministic signing input with the local exporter and verify the proof. Apply uniform failure and attempt limits. |
| §§8, 15, 19 | Match each result to one pending request. Use `simple-result` for successful termination or detach, `session-list-result` for a successful list and `history-result` for a successful history page. Use `request-failure` for codes 2, 6, 7, 9, 11 or unknown nonzero codes. Reject known codes outside request scope. Check ownership, IDs, state, exit information, page order, cursor progress, retention, authorization and message size. Empty arrays alone cannot identify the original request. |
| §§14–15, PJ005 | Check TERM, command, environment and name syntax, PTY existence, read-only rights, takeover, replay offsets and mode restoration. Apply §14.6 rejection to bad opening parameters. Cover requires selection and successful opt-in. Require a two-byte prefix and 263-byte payload, count at most 254 and zero padding. Validate scheduling, backpressure and crossed exit separately. |
| §16 | Check native path syntax, drive, root use and confinement. Invalid component contents receive INVALID_PATH. Unknown operations, algorithms and resume modes follow the UNSUPPORTED rules. Match IDs and operation phases. Require metadata exactly on successful stat, validate path-specific attributes, hash choice, accepted resume form, token, prefix, offsets, totals, integrity, receipt and publication. Metadata size can exceed the transfer bound. |
| §17 | Check initiator, binding, consent, revocation and deadlines. Reject unsupported actions before prompting, including mount without 3 on an otherwise valid kind-3 Channel. Check the declared transfer size and digest. For mounts use the READY name kind, match the sole pending call, require the corresponding success shape, bound reads by the request and verify live handles. Unknown operations receive UNSUPPORTED. |
| §18 | Check mode selection, initiator, address syntax, canonical IP forms, policy and live rule ID. Only a dynamic flow carries its target. Only successful remote rule setup returns a bound socket. Check the requested port, per-flow authorization, half-close order and teardown. |

## Reproducing the initial checks

From the protocol repository root, using the Rust `cddl` CLI 0.10.7 on the search path, run `cddl --ci compile-cddl --cddl specs_en/stpt.cddl`. The tool is only needed for validation. The following Python 3 example checks the [PK002](VECTORS.md) positive frames and signing input offline.

```python
import json
import subprocess
import tempfile
from pathlib import Path

schema = Path("specs_en/stpt.cddl")
vectors = json.loads(Path("specs_en/vectors.json").read_text(encoding="utf-8"))
with tempfile.TemporaryDirectory() as directory:
    data = Path(directory) / "payload.cbor"

    def check(grammar, payload):
        data.write_bytes(payload)
        subprocess.run(["cddl", "--ci", "validate", "--cddl", grammar,
                        "--cbor", data], check=True)

    for example in vectors["messages"]:
        frame = bytes.fromhex(example["frame_hex"])
        width = 1 << (frame[0] >> 6)
        size = int.from_bytes(frame[:width], "big") & ((1 << (8 * width - 2)) - 1)
        assert 0 < size == len(frame) - width
        check(schema, frame[width:])

    local = Path(directory) / "signed.cddl"
    local.write_text("root = auth-signed-data\n" + schema.read_text(encoding="utf-8"),
                     encoding="utf-8")
    check(local, bytes.fromhex(vectors["authentication"]["signed_cbor_hex"]))
```

On 2026-12-14 the schema compiled and all 40 payloads and the signing input matched. Eight structural PK002 cases failed the grammar as expected, covering the body type, key type, unknown message, empty versions, empty terminal and file data, short Session ID and missing success socket. Six structurally valid cases require separate checks for an unoffered version, offset gap, disabled history, cell count, padding and ordinary data under cover. The remaining ten cases concern framing or original CBOR bytes. Check those before applying the grammar. The [PL003 review](../docs_en/PL003_REVIEW.md) records the draft-105 comparison, corrections, all 24 rejection results and additional probes.
