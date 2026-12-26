# PL008 decision 1 — first final wire version
**2026-12-26 · draft-117.** [PK007](PK005_IANA.md) replaces PK005 for the next W3 review. Resolve ALPN and the UDP service name only. Keep explicit ports for both profiles. The earlier assessment below does not approve a release.


Update 2026-12-19. Draft-114 §13.2 allows code 7 in REQUEST_RESULT under §12.6. Use code 10 for the wrong-scope example. The original assessment below concerns the earlier draft.

**HOLD · 2026-12-14 · reviewer Codex.** Do not publish or activate wire `0x00000001`. The deployed wire remains `0xFF000001`. Preserve the draft corpus and keep mixed support confined to tests. PL008 remains open because publication is conditional on approval. No final artifacts, draft retirement date or program release are authorized by this decision.

2026-12-20. [PL009 results](PL009_REVIEW.md) cover selected and inactive capabilities 1–6 in both roles. Include them alongside RL007 in the next W1–W6 assessment. The HOLD remains in force.

## Review basis

Apply [PK004](RELEASE_CRITERIA.md#decision-procedure) without changing its thresholds. The assessed text was draft-111. Draft-112 records this decision only. The reviewed working trees are based on protocol `2c93a67e05af04b8d4df63cf110d466e05a5e896` and program `110deecc0388a960b0ba031dc2023c064ac3f3c3`, with uncommitted changes including new files. The base commits alone cannot reproduce this candidate. See the input digests below.

The matrix applies to both roles and profiles unless narrowed in the row. Source inspection is platform independent. Local runs used Windows amd64 and stpt 0.7.33-3. PK003 verdicts refer to the criterion as a whole. A failed implementation check does not imply that the grammar is wrong.

| Criterion | Verdict | Evidence and rationale |
|---|---|---|
| W1 · scope | PASS | [PL001 and PL002](../specs_en/PROTOCOL.md#scope-for-stpt-10-pl001) dispose of §§0–19 and Security Considerations. Both transport profiles, trust modes, user methods, six optional IDs, dependencies and exclusions are explicit. The provisional identifier policy is unambiguous. Its adoption remains W3. |
| W2 · schema and allocations | PASS | [PL003](PL003_REVIEW.md) and [semantic rules](../specs_en/SCHEMA.md) apply to the unchanged schema. Drafts 107–111 changed deployment, isolated test policy and evidence without reallocating fields or IDs. Both corpora passed the repeated grammar checks including §13.2. The Client disagreement is recorded under W4. |
| W3 · transport identifiers | BLOCKED | [PK005](PK005_IANA.md) contains two application drafts. Neither assignment nor an approved alternative exists. [PL004](PL004_REVIEW.md) defines how to deploy and verify a chosen destination. It cannot confer an assignment. |
| W4 · versions and error scope | FAIL | [PL005](PL005_REVIEW.md) passed both roles, including all ten baseline transition rows, exact frames and malformed fixtures. The Client still treats known non-request codes as ordinary failures in REQUEST_RESULT. The corpus omits that negative branch. See finding 1. |
| W5 · independent exchanges and features | BLOCKED | [PL006](PL006_REVIEW.md) demonstrated independent baseline core exchanges in both directions and all 36 HELLO cases. The index covers 446 mandatory keyword occurrences. The supplied results do not establish active use and rejection of inactive traffic for each capability on the reviewed candidate. See finding 2. |
| W6 · security | FAIL | [PL007](PL007_REVIEW.md) covers the threat model, both groups and suites, admission, sizes and independent primitives. Its ALPN correction passed again. W6 also requires resolution of findings that violate applicable requirements. Finding 1 still violates §§0.2 and 13.2. The separate §13.5 availability risk remains assigned to RL003. |

Any one outstanding row prevents publication. Resolving W3 alone cannot reverse this decision. W4 and W6 share one defect and one correction.

## Finding 1 — wrong error scope

[PL003](PL003_REVIEW.md) identified this issue before PL006. Inspection of the current Client confirms it. For an authenticated Connection with pending request ID 1, send the complete frame `0882181da200010107`. Its eight-byte CBOR payload is `[29, {0: 1, 1: 7}]`. Code 7 is CHANNEL_REJECTED and has stream scope only. The required result is Connection close 1, PROTOCOL_VIOLATION.

The message decoder checks the envelope, `client::reply` checks type, sender and phase, and `exchange_request` checks the ID. In `src/control.rs`, `result_code` accepts every unsigned value. In `src/client.rs`, `failed_result` returns `Ok(Some(7))` instead of closing. The REQUEST_RESULT branch in `src/wire/parser_fuzz.rs` expects the same permissive behavior. This is a source-inspection failure. No live peer result for this counterexample is claimed. [The CDDL checker](check_pl003.py) already probes codes 0 through 12 and correctly rejects 7.

**RL007 acceptance.** Update the Client and independent parser expectation. Add an authenticated controlled-peer regression on each isolated wire version. Use a valid outstanding ID and appropriate result body. Verify the following at the peer and locally.

| Result code | Expected outcome |
|---|---|
| 0 | Success with the request-specific fields. |
| 2, 6, 7, 9, 11 | Valid request error in its applicable context. Complete an unrelated authorized request on the same Connection. |
| 1, 3, 4, 5, 8, 10 | Close the Connection with error 1. Do not return an ordinary request failure. |
| Unknown, including 12 and an unrecognized private code | Apply INTERNAL_ERROR at request scope. Confirm continued usability. |

Keep the original draft fixtures intact. Include the missing and non-integer code cases and a mismatched request ID as separate controls. Record actual observed outcomes and rerun W4 and W6.

**Follow-up on 2026-12-17.** [RL007 results](https://github.com/berbunda/stpt/blob/main/docs_en/TESTS.md#rl007-request-result-scope) reproduce the old failure and record the correction in 0.7.33-5 on both wire versions. Use these results when reassessing W4 and W6. The original matrix and digests above and below refer to 0.7.33-3. The HOLD remains in force.

## Finding 2 — feature evidence

The [index](PL006_INDEX.md) identifies checks. Each passing verdict requires observed evidence. In particular, the Client harness can inject a joint 2 and 3 offer on Windows and observe the mount flag. The Windows Server selects 2 only. The [earlier Linux review](https://github.com/berbunda/stpt/blob/main/docs_en/RF_REVIEW.md) provides native mount evidence for another build. The current record does not connect that result to an unchanged candidate path and a corresponding inactive attempt. An omitted or declined HELLO alone does not demonstrate the receiver's handling of a later extension message.

**PL009 acceptance.** For IDs 1–6, record the role, revision, profile, negotiated parameters, expected and actual effects, and verdict for selected use and for omitted or declined operation under [T08](../specs_en/CONFORMANCE.md) and the [candidate scenarios](../specs_en/CONFORMANCE-1-candidate.md). Distinguish an inactive message type from a refused Channel action. In particular, check 3 with and without 2, denial without a prompt or mount, and 6 with and without Attachment opt-in. Include the applicable file, consent, forwarding, history and cover observations. A focused peer is sufficient for an exchange. Reuse earlier runs only with a documented comparison of the relevant paths. Missing effects remain BLOCKED. The four-platform program matrix stays under RL002.

## W3 disposition and next decision

On 2026-12-14 the [IANA ALPN CSV](https://www.iana.org/assignments/tls-extensiontype-values/alpn-protocol-ids.csv) had no STPT entry or matching token. The [service registry](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.csv) had no service named `stpt`. Port 843 falls in the unassigned range 834–846. Absence provides no reservation or refusal. Keep explicit ports for candidate tests. No application was sent.

1. Complete PK007 for both identifiers with authoritative outcomes or, if unavailable, an explicit reviewed deployable alternative. Reconcile §§6, 9 and 10, deployment, pins, rotation, reconnect and rollback. Recheck both registries.
2. Close RL007 and PL009 with evidence. For RL003 retain the [§13.5 deviations](PL007_REVIEW.md#threats-evidence-and-residual-risk) and the required capacity, signer and recovery checks. Quotas are a SHOULD. The availability finding alone does not change it into a wire MUST.
3. Freeze the revised inputs. Record immutable revisions or digests, compare changes and rerun affected checks. Carry evidence forward only with a reason. Issue another dated W1–W6 decision. Only six PASS verdicts permit the PL008 publication step described in [PK004](RELEASE_CRITERIA.md#version-transition-checks). A1–A5 require a separate program decision.

## Reproduction and input identity

Run the first three commands from stpt-protocol and the last from stpt. The two checkers and public fixture files are part of the assessed working tree.

```text
python docs_en/check_pl003.py path/to/cddl
python docs_en/check_pl003.py path/to/cddl --candidate
python docs_en/check_pl006.py
cargo test --offline --locked --bin stpt
```

Per corpus the checker accepted 40 messages and the signing input, rejected eight malformed structures, recognized six contextual cases and passed 84 probes. The index matched 243 lines. The binary run passed 363 tests with eight ignored. Ignored tests provide no evidence. All six program digests from PL007 matched. Carry forward its trust, OpenSSL and RK008 observations within their reported scope. The participation of shared libraries and historical platform limits remains as documented there.

SHA-256 uses LF-normalized repository files and original bytes for the two registry downloads. These identify review inputs only.

| Input | SHA-256 |
|---|---|
| specs/PROTOCOL.md before the decision, draft-111 | `df2312dab7af86b46000bf1068af1a9388f1d9b14c5eba360c4be8a327279de7` |
| specs/stpt.cddl | `38e37ce09272052557ac0382b143ae23810852aa17c61617174af09f9cbb0710` |
| specs/vectors.json | `7cc4fd59ad92c40772a029fe689d5162adc8ef884ead219abc2a65bc1886f322` |
| specs/vectors-1-candidate.json | `060b58ed621144cca4e7371842e911e02af01bfcf60579d8d12d8db3fc3731a9` |
| specs/CONFORMANCE-1-candidate.md | `c538d00611820aaf7138ec2ca3cc0af1e0f547d8d4b536a3961553d4649637bb` |
| docs/PL006_INDEX.md | `c9e3cbe9af753627a05d8cbf5151ff087f65a6daa701a9dd6345a675518f9bda` |
| stpt/src/control.rs | `165edb22cccaca9857031cd1d01eba1dabd94923229de0bef367a9002dd6af81` |
| stpt/src/client.rs | `5c836e89eaef59dd3dee920713b2cceac1157c8943216bd9c502f96ab7139b5d` |
| stpt/src/wire/parser_fuzz.rs | `f3c1db5ccbfd342f0e329eb6a54c225df124cec4ee71812ae097a8b4c4d9e6bd` |
| ALPN CSV, 60 records | `17657e7abe2e82dafe7761315f632aa2f8b6211bc91c2201aceb9133ce3cd646` |
| Service CSV, 14548 records | `c4347af15b8942eb52d0ae8a4fb9eb337c309fe8c2d73ddab266051d4ee4fb4c` |
