# PL003 — draft-105 schema and allocation review

Update 2026-12-19. Draft-114 §13.2 allows code 7 in REQUEST_RESULT under §12.6. Use code 10 for the wrong-scope example. The original assessment below concerns the earlier draft.

Reviewed 2026-12-14 by Codex against [W2](RELEASE_CRITERIA.md). The [schema](../specs_en/stpt.cddl) compiled and the checks below passed after the corrections recorded in [draft-106](../specs_en/PROTOCOL.md). Wire version `0xFF000001` and the [draft-99 fixtures](../specs_en/VECTORS.md) remain unchanged. Repeat W2 on the frozen candidate before PL008.

## Identifier reconciliation

Read each row in numerical order. C and S denote Client and Server. Capability 0 in PK002 is a fixture marker for core messages. It is reserved in HELLO.

| Namespace and IDs | Assignments | Dispatch |
|---|---|---|
| Core 1–8 | CLIENT_HELLO, SERVER_HELLO, CHANNEL_OPEN, AUTH_REQUEST, AUTH_RESULT, TERMINAL_ATTACHED, TERMINAL_DATA, TERMINAL_STDERR | Control, opening or terminal according to §§8, 10, 12, 14 |
| Core 24–31 | TERMINAL_EOF, TERMINAL_RESIZE, TERMINAL_SIGNAL, TERMINAL_EXIT, SESSION_TERMINATE, REQUEST_RESULT, SESSION_DETACH, SESSION_LIST | First four terminal, last four control |
| 1 · 0x4000–0x4007 | FILES_READY, FILE_REQUEST, FILE_RESULT, FILE_ENTRIES, FILE_ACCEPTED, FILE_DATA, FILE_END, FILE_RECEIVED | C opens kind 2 |
| 2 · 0x4010–0x4017 | ACCESS_PENDING, ACCESS_APPROVED, ACCESS_START, ACCESS_READY, ACCESS_DATA, ACCESS_END, ACCESS_RESULT, ACCESS_DENIED | S opens kind 3 on one live binding |
| 3 · 0x4018–0x401A | MOUNT_READY, MOUNT_CALL, MOUNT_REPLY | Requires 2 and kind 3 action 3 |
| 4 · 0x4020–0x4022 | FORWARD_READY, FORWARD_CONNECTED, FORWARD_DATA | C opens kind 4. Kind 5 opens from C for local/dynamic and S for remote |
| 5 · 0x4030 | SESSION_HISTORY | C on control, S replies with core 29 |
| 6 · 0x4040 | TERMINAL_CELL | Both directions on opted-in writable PTY, kind 1 opened by C |

* **Versions (§§5, 11).** Zero and 0x80000000–0xFEFFFFFF are reserved. Final 1–0x7FFFFFFF and draft 0xFF000000–0xFFFFFFFF exclude GREASE. The proposed final 1 is inactive. Prefer the highest common final, otherwise the highest common draft. Never select a reserved, deprecated or unoffered version.
* **GREASE (§11.5).** Repeat the byte `(digit << 4) | 0x0A` twice for capability IDs and four times for versions, for all 16 digits. Ignore such offers even inside public ranges. These reservations apply only in their respective namespaces. The draft ID and capabilities 1–6 do not collide.
* **Messages and capabilities (§11).** Message 0 is reserved. The public message ranges are 1–0x3FFF for core and 0x4000–0xEFFFFFFF for extensions. Gaps including 9–23 are unassigned. Capability IDs have their own public range 1–0xEFFFFFFF. Private use begins at 0xF0000000 in each space. Private messages require negotiated private support. Unknown or inactive types close the Connection. Unknown body extensions remain subject to §7.4.
* **Methods and Channels (§§12, 14).** Ignore unknown advertised methods including 0. Reject retired 1–3 and absence of 4. Only 4 and 5 can authenticate. Channel kind 0 is reserved. Kinds 1–5 are accounted for above. Control stream ID 0 has no CHANNEL_OPEN. Refuse an unsupported kind at stream scope. A prohibited initiator or inactive assigned kind violates the Connection rules.
* **Errors (§13.2).** Connection codes 0–6 and 8, stream codes 0, 2, 5–7, 9 and 10, request codes 0, 2, 6, 9 and 11. Code 0 includes successful results. Unknown codes map to INTERNAL_ERROR. Private codes start at 0xF0000000. QUIC application errors must fit the transport integer representation. File, access and mount statuses 0–15 (§16.7) and forwarding statuses 0–9 (§18.7) are separate spaces. Unknown nonzero statuses mean IO_ERROR and FAILED respectively.

## Field and semantic review

The [validation guide](../specs_en/SCHEMA.md) gives the order of checks. The table records the comparison of each message family and its parameter maps with the specification. A successful structural match alone never authorizes an operation.

| Sections | Grammar comparison | Additional checks |
|---|---|---|
| 7–8, 10–11, 13 | Two-element envelope, integer keys, extensions, version lists, receiver limits, capability profiles and maxima, methods, opening and result variants | Check raw encoding before decoding, enforce 65535 minimum and depth 16 support, handshake order and stream credit. Ignore bad individual offers, reject invalid selections. Check mode uniqueness, subset and dependency rules. |
| 12 | Method 4 excludes keys 4 and 5. Method 5 excludes 4 and requires 1–4 certificates. Account ≤256 bytes. Separate five- and six-element signature inputs | Match OID to SPKI/signature lengths 1334/2420, 1974/3309 or 2614/4627. Check leaf digest, chain, exporter, grants and attempt count. |
| 14–15, PJ005 | Separate create/attach maps, TERM and size fields, command and environment, 16-byte IDs, offsets, nonempty I/O, signal IDs 1–7, exclusive exit fields and 255-byte cell | Validate PTY mode, syntax, ownership, takeover, replay, exit ordering, direction, 265-byte frame, count, padding and cadence. Report-only signals 8–14 never request delivery. |
| 8.4, 15, 19.6 | Termination, detach, list and history IDs, request-scoped errors, list state 1–3, 32-byte fingerprints, history up to 64 entries of 1–4096 bytes | Correlate request IDs. Check state-dependent exit and removal fields, ordering, cursor progress, retention, read permission and revocation. |
| 16 | Operations 1–7, path kinds 0/1, metadata kinds 0–3, times, mode bits, hash IDs 1/2, sizes, digests, resume modes 0–2, tokens and receipt | Validate paths and native authority, operation ID sequence from zero, result metadata only for stat, offsets and sums ≤2^61−1, prefix, algorithm, publication and receipt. Read resume requires 0 < offset ≤ total. Retained upload can start at zero. |
| 17 | Actions 1–3, create-only size, approval and transfer variants, mount name kind, operations 1–5 and corresponding success or failure payloads | Bind consent to one live Attachment. Refuse unknown actions before prompting. Return UNSUPPORTED for an unknown mount operation. Check deadlines, handles, read count, confinement, revocation and teardown. |
| 18 | Rule modes 1–3, nested host kinds 1–3, ports, 62-bit stream ID, result sockets and 1–61440 byte chunks | Match live rule, mode, direction, target and actual port. Enforce canonical address, policy, cancellation, half-close and deadlines. |

## Evidence and limits

Windows amd64, Python 3.15.3, Rust cddl CLI 0.10.7 and STPT 0.7.33-0. Run the first command in the protocol repository with the CLI on PATH or pass its executable path as the last argument. Run the second in the adjacent program repository.

```text
python docs_en/check_pl003.py
cargo test --locked --offline --bin stpt protocol_vectors
```

The [checker](check_pl003.py) matched all 40 unique name/type/capability assignments, all positive payloads and the unframed signing input. It checked 84 additional structural probes including all Channel kinds, method 5 shape, scoped errors, metadata, chunk and history bounds. Dummy certificate bytes and repeated history IDs in boundary probes test structure only.

All six Rust tests passed. They compared the checkout with the snapshot, checked nine length prefixes, deterministic round trips, negotiation, proof verification with correct and changed exporters, capability examples and all 24 expected PROTOCOL_VIOLATION outcomes.

| PK002 rejections | Layer and observed outcome |
|---|---|
| 3 length/FIN, 7 raw CBOR | Rust rejected before message dispatch. No CDDL verdict needed. |
| 8 structural | Rust rejected. CDDL rejected non-map body, non-integer key, unknown type, empty versions, empty terminal data, short Session ID, empty file data and success without socket. |
| 6 contextual | CDDL accepted the shapes. Rust rejected the unoffered version, offset gap, inactive history, bad padding, bad count and ordinary data under cover. |

**Implementation follow-up for PL006/RL002.** In STPT 0.7.33-0, `src/control.rs::result_code` accepts any unsigned code and `src/client.rs::failed_result` returns nonzero codes as failures. Add a peer test and enforce §13.2 for known out-of-scope codes before claiming Client conformance. PK002 does not exercise this case. This review covers the specification and grammar. It supplies no independent peer, authorization or platform evidence.

SHA-256 of UTF-8 text with LF line endings, including the final newline:

| Input or result | Digest |
|---|---|
| PROTOCOL.md draft-105 input | `edac9ca3776fdae02cd397cc11be77b8a78cf058cf43b41ee0a3d5573c8122b8` |
| PROTOCOL.md draft-106 result | `9151647362242762be11f84f224754d1e82436ce60ef1198bd8c11f711df3612` |
| stpt.cddl result | `38e37ce09272052557ac0382b143ae23810852aa17c61617174af09f9cbb0710` |
| vectors.json | `7cc4fd59ad92c40772a029fe689d5162adc8ef884ead219abc2a65bc1886f322` |
