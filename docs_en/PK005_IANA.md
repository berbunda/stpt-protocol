# PK005 — STPT transport identifiers

Decision and registry check on 2026-12-14. Both requests below are drafts. No submission, assignment or rejection is recorded. PK005 and release criterion [W3](RELEASE_CRITERIA.md) remain open.

| Identifier | Current draft | Decision for 1.0 |
|---|---|---|
| TLS ALPN | `stpt` | Request the same four octets, independent of wire version. Keep the public release on hold pending disposition. |
| Service name | No registered name | Request `stpt` for UDP only. |
| Server port | Explicit UDP port | Request one IANA-selected User Port. Until adoption, configure the destination and listener explicitly in candidate tests. There is no implicit 1.0 port. |

## PL010 — readiness on 2026-12-23

**Not ready to file.** Keep ALPN `stpt` across both profiles and the UDP service name `stpt`. Request one User Port (1024–49151) and leave the preferred number blank on the [IANA form](https://www.iana.org/form/ports-services). No privileged bind is needed. From draft-115 and 0.7.33-23 both endpoints specify ports explicitly. Use `:843` to preserve an old destination. There is no port fallback or automatic trust transfer.

Rechecking the CSVs linked below found no matching service name ignoring case, ALPN name or octets `73 74 70 74`. This snapshot reserves nothing. SHA-256 of the original downloads

- ALPN (2026-12-01) `17657e7abe2e82dafe7761315f632aa2f8b6211bc91c2201aceb9133ce3cd646`
- UDP / IANA (2026-12-17) `4247da705f2f415e1f3077a620b0870ba6483af462362e06c31ba40a003b5598`

1. PL011. Both references follow a moving main branch. The local remote-tracking tree has `specs/` while the forms cite `specs_en/`. Publish the reviewed revision including the [IANA considerations](../specs_en/PROTOCOL.md#iana-considerations) and verify both commit-pinned links without authentication.
2. PL012. For question 7 justify a predictable first connection from a hostname alone. Explicit configuration works but requires distributing the port to each Client. Compare DNS SRV, a dynamic port and a shared QUIC endpoint. For question 8 describe implementation maturity and the scope of independent testing accurately.
3. PL013. Verify references, assignee and contact details, consent and authority to file. Recheck both registries. Neither application has been submitted. PK005 and W3 remain open.

## Registry evidence

The [IANA ALPN registry](https://www.iana.org/assignments/tls-extensiontype-values/#alpn-protocol-ids) contained no entry for STPT or the exact sequence `73 74 70 74` in the [ALPN CSV](https://www.iana.org/assignments/tls-extensiontype-values/alpn-protocol-ids.csv). The name and bytes are proposed under [RFC 7301 §6](https://www.rfc-editor.org/rfc/rfc7301.html#section-6), Expert Review.

In the [IANA service and port CSV](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.csv), a case-insensitive service-name lookup found no `stpt`. Checking both individual numbers and inclusive ranges put 843 within the unassigned block 834–846. These observations confer no reservation. Recheck both registries before submission and before release.

Under [RFC 6335 §8.1.2](https://www.rfc-editor.org/rfc/rfc6335.html#section-8.1.2), a System Port requires IETF Review or IESG Approval and a reason a User Port cannot work. STPT authenticates the Server independently of local bind privileges. A User Port suffices. Request Expert Review for one UDP port in 1024–49151 with no numerical preference. Do not select an unassigned number or a fixed dynamic port as a global service identifier. See [RFC 7605 §7.7](https://www.rfc-editor.org/rfc/rfc7605.html#section-7.7).

## ALPN application draft

Use the [general protocol registration form](https://www.iana.org/form/protocol-assignment).

| Field | Proposed value |
|---|---|
| Request | Register one TLS Application-Layer Protocol Negotiation (ALPN) Protocol ID |
| Protocol | STPT |
| Identification Sequence | `0x73 0x74 0x70 0x74` (ASCII `stpt`, case-sensitive, no terminator or length byte) |
| Reference | [STPT Protocol Specification](https://github.com/berbunda/stpt-protocol/blob/main/specs_en/PROTOCOL.md), §§5–7, 10–11 |

STPT provides authenticated remote terminal access and persistent Sessions over QUIC v1. The endpoints need to select STPT during TLS before interpreting any application stream. Both transport profiles use the same identifier. The Client offers only this protocol. The Server selects it when supported. A mismatch prevents STPT application traffic. The protected HELLO exchange negotiates the wire version and optional capabilities after Server verification.

## Service and port application draft

Use the [service name and User Port form](https://www.iana.org/form/ports-services). Request both a name and a number.

| Field | Proposed value |
|---|---|
| Service name | `stpt` |
| Description | Secure remote terminal access with persistent sessions over QUIC |
| Transport | UDP only |
| Port | One User Port selected by IANA |
| Reference | [STPT Protocol Specification](https://github.com/berbunda/stpt-protocol/blob/main/specs_en/PROTOCOL.md), §§3, 6–15 |

The Client initiates a unicast QUIC connection to a configured Server. A bidirectional control stream carries length-prefixed CBOR messages for negotiation, user authentication and Session control. Other bidirectional streams carry terminal input and output and optional services. A new authenticated Connection can reattach to an authorized retained Session.

| Form topic | Technical response |
|---|---|
| 1, 3. Discovery | No broadcast, multicast or host discovery. The listener carries the actual interactive service. |
| 2. UDP traffic | All application bytes use reliable QUIC streams. QUIC supplies congestion control, loss recovery, flow control, address validation, anti-amplification and path size handling. STPT bounds message sizes, concurrent work and idle or stalled exchanges. Optional terminal pacing remains subject to QUIC backpressure. No independent UDP data path. See [RFC 8085 §3](https://www.rfc-editor.org/rfc/rfc8085.html#section-3), [RFC 9000](https://www.rfc-editor.org/rfc/rfc9000.html) and [RFC 9002 §7](https://www.rfc-editor.org/rfc/rfc9002.html#section-7). |
| 4. Versioning | The same listener and ALPN serve compatible HELLO formats. The Client offers versions and capabilities inside TLS. The Server selects a common version or closes. |
| 5, 9, 10. Other transports | No TCP or SCTP assignment requested. Forwarded TCP connections are application operations inside STPT. |
| 6. Security | QUIC with TLS 1.3, hybrid key exchange, authenticated Server identity, no early data and fresh exporter-bound user authentication. Account and operation policy apply after authentication. No cleartext alternative. |
| 7. Need for a port | Independently configured Clients need a predictable first destination from a hostname alone. A dynamic listener requires prior endpoint distribution. STPT defines no discovery exchange. A dedicated assignment supports independent listeners and firewall configuration without requiring a shared QUIC front end or reusing another service's port. Explicit overrides remain possible. |
| 8. Development | Public draft, implemented in Rust for Windows and Linux, with published test vectors and conformance scenarios. Final wire approval and independent interoperability assessment remain outstanding. |
| 11. Distinction | Native STPT framing, authentication, multiplexing and Session reattachment are independent of SSH and HTTP. No HTTP or SSH endpoint is required. |

## Submission and release record

Before filing, obtain the assignee and authorized contact names and email addresses, consent to the applicable IANA terms and authorization to submit. Supply a publicly accessible, revision-pinned specification link matching the request. The repository links above track the main branch. Keep private contact details out of this file.

Record each request reference, disposition, date and public registry link independently. If a value differs from the request, review it before adoption. If registration is unavailable, document a separate deployable alternative under W3. A pending request cannot pass W3.

The [PL004 review](PL004_REVIEW.md) covers both trust modes and profiles, HELLO gating, address-bound pins and rotation proofs, explicit overrides and deployment guidance. Repeat the affected checks when the registry decisions are available. Never probe a previous port or another ALPN on failure. A new destination port needs its own trust decision. RL001 and RL004 cover program defaults and installation or migration tests.

The [PL008 registry recheck](PL008_DECISION.md#w3-disposition-and-next-decision) on 2026-12-14 confirmed the same status. W3 remains BLOCKED. The decision records the CSV digests and the conditions for reconsideration.
