# PK005 — STPT transport identifiers

## PL012 — technical review · 2026-12-26

**Recommendation for PL013.** Register ALPN `stpt` and the UDP service name `stpt` without requesting a port number. A configured destination already works. The [draft-116 proposal](../specs_en/PROTOCOL.md#iana-considerations) still includes one User Port. This review changes neither the specification nor the release decision. No request has been submitted.

### Why register the ALPN token?

A UDP destination routes packets to a listener. It cannot tell the TLS stack which application will parse the first stream. STPT expects its own HELLO and CBOR framing. Selecting HTTP/3 would promise a different stream format. The four lowercase ASCII octets identify the protocol by its short name. Including a profile or wire revision would duplicate choices made locally or in HELLO. Both profiles, trust modes and reconnects use the same token. After admission, failure to agree on ALPN closes QUIC with `0x0178` before HELLO, with no fallback (§6.3).

### Service registration and question 7

Choose **Service name only**, **UDP**, name `stpt` on the [IANA form](https://www.iana.org/form/ports-services). Leave the port field empty. For **Defined TXT keys** enter “None. STPT defines no DNS-SD TXT keys.” A registered name gives operators a common service label independent of the local port. It neither supplies a default number nor enables automatic discovery. See [RFC 6335 §7](https://www.rfc-editor.org/rfc/rfc6335.html#section-7) and [RFC 7605 §§7.1–7.2](https://www.rfc-editor.org/rfc/rfc7605.html#section-7.1).

| Option | Effect on first contact |
|---|---|
| Explicit port | An operator supplies the host and port together. Works today without discovery. Each Client needs that configuration. |
| Dynamic port | The Client needs the current binding before it can connect. A fixed number in 49152–65535 cannot serve as a global assignment. |
| DNS SRV | A record could advertise a target and port. Draft-116 defines no lookup, target selection or trust mapping for SRV. Operators would need to publish and maintain records. |
| Shared QUIC listener | An ALPN-aware front end could dispatch STPT. It requires coordination with the existing service and must preserve admission and identity checks. An unrelated service's assignment gives STPT no default. |
| One UDP User Port | A common default would let a Client derive the destination from a hostname alone and simplify firewall rules. A single listener covers all profiles, versions and Channels. No privileged port or separate Client allocation is needed. |

**Answer 7.** No unique number is requested. Distributing the endpoint with the Client configuration is sufficient for current deployments. Reconsider one IANA-selected User Port only if independently configured Clients need first contact by hostname alone and the alternatives above cannot meet that need.

**Before filing.** If the project adopts this recommendation, reconcile the specification, application fields and W3 criteria before pinning the public reference. Record the no-default decision explicitly. A voluntary choice does not establish that registration was unavailable. Keep both ports explicit (§6.6), never probe 843, and review pins and rotation proofs for the new host and port (§9.7). [W3](RELEASE_CRITERIA.md) remains open.

## Original request and review history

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
2. PL012. Technical assessment completed on 2026-12-26. See the recommendation above.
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
| Protocol | STPT (Secure Terminal Processing Tools) |
| Identification Sequence | `0x73 0x74 0x70 0x74` (ASCII `stpt`, case-sensitive, no terminator or length byte) |
| Reference | [STPT Protocol Specification](https://github.com/berbunda/stpt-protocol/blob/main/specs_en/PROTOCOL.md), §§5–7, 10–11 |

STPT provides authenticated remote terminal access and persistent Sessions over QUIC v1. The endpoints need to select STPT during TLS before interpreting any application stream. Both transport profiles use the same identifier. The Client offers only this protocol. The Server selects it when supported. A mismatch prevents STPT application traffic. The protected HELLO exchange negotiates the wire version and optional capabilities after Server verification.

## Service application draft

Use the [service registration form](https://www.iana.org/form/ports-services) under the PL012 recommendation, subject to project approval.

| Field | Proposed value |
|---|---|
| Service name | `stpt` |
| Defined TXT keys | None. STPT defines no DNS-SD TXT keys. |
| Description | Secure remote terminal access with persistent sessions over QUIC |
| Transport | UDP only |
| Port | None requested |
| Reference | [STPT Protocol Specification](https://github.com/berbunda/stpt-protocol/blob/main/specs_en/PROTOCOL.md), §§3, 6–15 |

## Technical description for the service form

STPT (Secure Terminal Processing Tools) provides interactive terminal access to a unicast Server over QUIC v1 and TLS 1.3. Each bidirectional stream carries frames. A QUIC variable-length integer gives the byte length of one deterministic CBOR array `[type, body]`. The type is unsigned and the body is a map with integer keys. The receiver checks the length before buffering. Terminal bytes travel inside messages.

1. The Client connects to the configured UDP endpoint, negotiates ALPN `stpt` and verifies the Server identity.
2. On stream 0, CLIENT_HELLO and SERVER_HELLO negotiate the wire version and capabilities. AUTH_REQUEST and AUTH_RESULT authenticate the user.
3. On a new bidirectional stream the Client sends CHANNEL_OPEN for a terminal. TERMINAL_ATTACHED identifies the Session and Attachment. The peers exchange input and output.
4. After loss the Client repeats the handshake, negotiation and authentication. It can request a retained Session by ID and output offset. Subject to authorization and retained data, replay precedes live output.

### Usage questions

1. **Addressing.** The listener uses unicast. No broadcast, multicast or IP anycast is required or specified. Reattachment needs the Server retaining the Session. TCP forwarding destinations are separate from this listener.
2. **UDP traffic.** All Channels share QUIC congestion control on the path. Loss detection uses acknowledgements and timers. Congestion reduces the sending window. QUIC recovers lost stream data within the sending budget, limits outstanding data by stream and Connection credit, respects path datagram size and limits amplification before address validation. STPT splits bulk transfers into bounded messages (default limit 65,535 bytes). Recommended defaults include 10 seconds for HELLO and 60 seconds for authentication and idle timeout. Optional terminal pacing cannot bypass QUIC. There is no separate UDP data stream. See [RFC 8085 §3](https://www.rfc-editor.org/rfc/rfc8085.html#section-3), [RFC 9000](https://www.rfc-editor.org/rfc/rfc9000.html) and [RFC 9002 §§6–7](https://www.rfc-editor.org/rfc/rfc9002.html#section-6).
3. **Discovery.** The listener carries the interactive service itself. There is no discovery exchange.
4. **Versions.** HELLO selects a common wire version after TLS. No common version ends the Connection before authentication. Compatible versions share the listener and ALPN.
5. **Transports.** UDP only. Forwarding TCP through a Channel needs no TCP allocation.
6. **Security.** Both profiles require hybrid key exchange, Server authentication and fresh exporter-bound user authentication. Account and operation policy restrict access. No cleartext mode or early data.
7. **Port.** No port requested under the [recommended option](#service-registration-and-question-7). The original alternative below requires a separate decision.
8. **Development.** Experimental [draft-116](../specs_en/PROTOCOL.md), Rust Client and Server for Windows and Linux, [vectors](../specs_en/VECTORS.md) and [scenarios](../specs_en/CONFORMANCE.md). The deployed wire is `0xFF000001`. [PL006](PL006_REVIEW.md) exercised both roles on Windows loopback with isolated candidate wire 1, Baseline, a pinned raw key and method 4. A test peer implemented its own STPT exchange but shared transport and cryptographic components. [PL009](PL009_REVIEW.md) covered selected and inactive capabilities on Baseline. These results do not establish interoperability with a separate product or complete cross-platform coverage. Final approval is pending.
9. **SCTP assignment.** None requested.
10. **SCTP features.** Not applicable.
11. **Distinction.** STPT multiplexes authenticated Channels and can resume a retained Session across Connections using its own framing. It requires neither SSH nor HTTP.

## Original port option for comparison

Only if the project retains the draft-116 request, select **Port number and service name** and leave the preferred number blank. For question 7 use the hostname-only rationale above and document actual deployment requirements before filing.

## Submission and release record

Before filing, obtain the assignee and authorized contact names and email addresses, consent to the applicable IANA terms and authorization to submit. Supply a publicly accessible, revision-pinned specification link matching the request. The repository links above track the main branch. Keep private contact details out of this file.

Record each request reference, disposition, date and public registry link independently. If a value differs from the request, review it before adoption. If registration is unavailable, document a separate deployable alternative under W3. A pending request cannot pass W3.

The [PL004 review](PL004_REVIEW.md) covers both trust modes and profiles, HELLO gating, address-bound pins and rotation proofs, explicit overrides and deployment guidance. Repeat the affected checks when the registry decisions are available. Never probe a previous port or another ALPN on failure. A new destination port needs its own trust decision. RL001 and RL004 cover program defaults and installation or migration tests.

The [PL008 registry recheck](PL008_DECISION.md#w3-disposition-and-next-decision) on 2026-12-14 confirmed the same status. W3 remains BLOCKED. The decision records the CSV digests and the conditions for reconsideration.
