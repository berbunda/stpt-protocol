# PL005 version transition review

2026-12-14 · [W4](RELEASE_CRITERIA.md#version-transition-checks) · draft-109 · stpt 0.7.33-1 · Windows amd64

## Fixture audit

The original [draft corpus](../specs_en/vectors.json) and [PK003 suite](../specs_en/CONFORMANCE.md) remain unchanged. The [candidate corpus](../specs_en/vectors-1-candidate.json) has format 1 and wire_version 1. The Rust test reconstructs it from the draft with the message encoder and compares the entire JSON value. Both checked-in program snapshots also match their protocol files after CRLF normalization.

| Frame | Draft payload / total bytes | Candidate payload / total bytes | Candidate frame including prefix |
|---|---|---|---|
| CLIENT_HELLO | 29 / 30 | 25 / 26 | `198201a300821a0a0a0a0a0101a201a200010101190a0aa020f6` |
| SERVER_HELLO | 20 / 21 | 16 / 17 | `108202a3000101a101a200010101038104` |
| unoffered-version | 8 / 9 | 12 / 13 | `0c8202a2001aff000001038104` |

The other 38 messages, 23 rejections and nine prefix examples are identical. The §12.3 input contains no separate version field. The fixed exporter reproduces the same signed bytes and valid ML-DSA-65 proof. The wrong exporter fails verification. Live tests sign again on each successful Connection.

SHA-256 over UTF-8 JSON with LF line endings

- D `7cc4fd59ad92c40772a029fe689d5162adc8ef884ead219abc2a65bc1886f322`
- F `060b58ed621144cca4e7371842e911e02af01bfcf60579d8d12d8db3fc3731a9`

## Observed results

Both roles passed all ten [T07 rows](../specs_en/CONFORMANCE-1-candidate.md#t07-transition-matrix) over loopback QUIC with the baseline profile and raw keys. Each role completed eight fresh logins and observed error 3 for both disjoint pairs. The actual Server chose F in both mixed orders and D when only D was common. The actual Client offered its configured list plus GREASE and accepted only permitted answers. A forced error 3 on a mixed offer also stopped login. The listener saw no second attempt during login or the following 50 ms.

The Server ignored GREASE, zero, reserved and disabled offers, returned error 3 without overlap and rejected an oversized element alongside D with error 1. The Client closed with error 1 before authentication for all six invalid answers in the suite. Selector tests cover all 16 GREASE patterns and stale offers. The enabled set is task-local in tests. Ordinary builds retain D alone.

Both corpora passed exact frame and contextual rejection checks in Rust, including the unknown HELLO field, GREASE capability and file profile negotiation. CDDL independently accepted 40 messages and the signing input per corpus, rejected eight structural errors, accepted six structurally valid negative cases and passed 84 probes. Rust covers the remaining ten raw cases and enforces the contextual errors.

## Reproduction

From the protocol checkout with the [PL003 prerequisites](PL003_REVIEW.md), then from the program checkout with dependencies available offline, run the following commands. Windows account tests require normal user access to the test key files.

```text
python docs_en/check_pl003.py path/to/cddl
python docs_en/check_pl003.py path/to/cddl --candidate

cargo check --offline --locked --bin stpt
cargo test --offline --locked --bin stpt -- pl005 protocol_vectors hello::tests
cargo test --offline --locked --bin stpt
```

The ordinary build check passed. The focused run passed 17 tests. The full binary suite passed 357 with eight ignored. These results cover the W4 transition checks. The complete candidate PK003 campaign, independent interoperability and feature evidence remain separate release work under [the release criteria](RELEASE_CRITERIA.md). Repeat against the frozen publication artifacts. PK005 registration remains open.
