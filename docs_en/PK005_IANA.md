# PK008 — STPT ALPN registration

**Status as of 2026-12-27.** The applicant reported submitting the ALPN `stpt` request and receiving an IANA ticket number. A decision is pending. PK008 replaces PK007. W3 remains open.

**Scope.** No application for a service name or port number was filed or is required for release. Reconsider a service name only if IANA recommends it. Both endpoints use explicit UDP ports. The local systemd unit `stpt.service` is independent of the IANA registry.

**Notification assessment · draft-118.** The ALPN fields, handshake and interoperability are unchanged. The pinned draft-117 ALPN section remains accurate. Keep the existing request and reference. No notification or second filing is needed.

## When to notify IANA

This is STPT project policy. For each specification revision or security fix, the maintainer compares the change with the last submission or registry entry for **each identifier separately**. Neither patch size nor vulnerability severity determines whether to contact IANA.

| Effect of the change | Action |
|---|---|
| Editorial correction, translation, or implementation fix that restores specified behavior, such as rejecting malformed CBOR | No notification if the registration and its reference remain accurate. |
| New capability or revised HELLO negotiation | Check whether conforming peers can still negotiate safely under `stpt` and whether the cited text still describes the registered protocol. If both hold and the fields are unchanged, no notification is needed. |
| The protocol name, ALPN bytes, service description, transport, contact or reference needs correction, or the cited text now directs implementers to unsafe behavior | Correct the affected draft or contact IANA as described below, even for a one-line change. |
| Peers using the same ALPN could interpret the exchange incompatibly, or compatibility is uncertain | Consult IANA about the affected registration before reusing the identifier for the changed exchange. Assess whether a new identifier and a separate application are needed. |

### How to handle a change

1. **Before filing**, amend the draft and repeat the affected PL013 checks. **While pending**, the authorized contact replies in the existing IANA thread with the changed fields, rationale and compatibility impact. **After registration**, request an update to the affected entry through IANA and check the published result. A new draft number alone requires no new application.
2. When replacing a reference, preserve the previous revision. Verify the new public commit, section anchor and digest as in [PL011](PL011_REVIEW.md). Supply both URLs and a short summary of the differences. Check both references even if only one request needs updating.
3. Record the date, revision, affected identifier, compatibility assessment, decision and rationale in the change or release review. Track any correspondence and outcome separately. Keep private details and undisclosed findings out of public records.

**Security fixes.** Ship urgent fixes and coordinate user advisories independently of IANA's response. If the registration is affected, contact IANA promptly with the minimum safe detail. For an embargoed issue, arrange a confidential channel before sharing sensitive information. A registry update does not replace a security advisory.

Registry procedures and context are described in [RFC 7301 §6](https://www.rfc-editor.org/rfc/rfc7301.html#section-6), [RFC 9847 §16](https://www.rfc-editor.org/rfc/rfc9847.html#section-16) and [RFC 6335 §8](https://www.rfc-editor.org/rfc/rfc6335.html#section-8).

## PL012 — technical review · 2026-12-26

**Historical plan · 2026-12-26.** [Decision §78](../specs_en/DECISIONS.md) supersedes the service name proposal from §74.

### Why register the ALPN token?

A UDP destination routes packets to a listener. It cannot tell the TLS stack which application will parse the first stream. STPT expects its own HELLO and CBOR framing. Selecting HTTP/3 would promise a different stream format. The four lowercase ASCII octets identify the protocol by its short name. Including a profile or wire revision would duplicate choices made locally or in HELLO. Both profiles, trust modes and reconnects use the same token. After admission, failure to agree on ALPN closes QUIC with `0x0178` before HELLO, with no fallback (§6.3).

### Service registration and question 7

Archived option only. Choose **Service name only**, **UDP**, name `stpt` on the [IANA form](https://www.iana.org/form/ports-services). Leave the port field empty. For **Defined TXT keys** enter “None. STPT defines no DNS-SD TXT keys.” A registered name gives operators a common service label independent of the local port. It neither supplies a default number nor enables automatic discovery. See [RFC 6335 §7](https://www.rfc-editor.org/rfc/rfc6335.html#section-7) and [RFC 7605 §§7.1–7.2](https://www.rfc-editor.org/rfc/rfc7605.html#section-7.1).

| Option | Effect on first contact |
|---|---|
| Explicit port | An operator supplies the host and port together. Works today without discovery. Each Client needs that configuration. |
| Dynamic port | The Client needs the current binding before it can connect. A fixed number in 49152–65535 cannot serve as a global assignment. |
| DNS SRV | A record could advertise a target and port. Draft-117 defines no lookup, target selection or trust mapping for SRV. Operators would need to publish and maintain records. |
| Shared QUIC listener | An ALPN-aware front end could dispatch STPT. It requires coordination with the existing service and must preserve admission and identity checks. An unrelated service's assignment gives STPT no default. |
| One UDP User Port | A common default would let a Client derive the destination from a hostname alone and simplify firewall rules. A single listener covers all profiles, versions and Channels. No privileged port or separate Client allocation is needed. |

**Answer 7.** No port number is requested. Operators distribute the host and UDP port together. This works without service discovery or a shared listener.

**Release impact.** [W3](RELEASE_CRITERIA.md) requires an ALPN decision and checks of explicit and missing ports (§6.6) and address-bound trust (§9.7).

## Original request and review history

PK005 proposed one IANA-selected UDP User Port on 2026-12-14. The project cancelled that proposal before filing. The registry checks below are historical snapshots.

## PL010 — readiness on 2026-12-23

Draft-115 and 0.7.33-23 removed implicit UDP 843. To keep an existing destination, specify its verified port explicitly. There is no port fallback or automatic trust transfer.

Rechecking the CSVs linked below found no matching service name ignoring case, ALPN name or octets `73 74 70 74`. This snapshot reserves nothing. SHA-256 of the original downloads

- ALPN (2026-12-01) `17657e7abe2e82dafe7761315f632aa2f8b6211bc91c2201aceb9133ce3cd646`
- UDP / IANA (2026-12-17) `4247da705f2f415e1f3077a620b0870ba6483af462362e06c31ba40a003b5598`

1. [PL011](PL011_REVIEW.md). Verified both public references to draft-117 on 2026-12-27.
2. PL012. Technical assessment adopted on 2026-12-26.
3. [PL013](#pl013). Both drafts reviewed on 2026-12-27. PK008 and W3 remain open.

## Registry evidence

The [IANA ALPN registry](https://www.iana.org/assignments/tls-extensiontype-values/#alpn-protocol-ids) contained no entry for STPT or the exact sequence `73 74 70 74` in the [ALPN CSV](https://www.iana.org/assignments/tls-extensiontype-values/alpn-protocol-ids.csv). The name and bytes are proposed under [RFC 7301 §6](https://www.rfc-editor.org/rfc/rfc7301.html#section-6), Expert Review.

In the [IANA service and port CSV](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.csv), a case-insensitive service-name lookup found no `stpt`. Checking both individual numbers and inclusive ranges put 843 within the unassigned block 834–846. These observations confer no reservation.

The service name is independent of port allocation. See [RFC 6335 §7](https://www.rfc-editor.org/rfc/rfc6335.html#section-7).

## ALPN application draft

Use the [general protocol registration form](https://www.iana.org/form/protocol-assignment). Use Request for the assignment type and Registry for the registry name. Use the paragraph below the table for the justification. In Additional Information include Protocol, Identification Sequence and the full Reference URL with its fragment.

| Field | Proposed value |
|---|---|
| Request | Register one TLS Application-Layer Protocol Negotiation (ALPN) Protocol ID |
| Registry | TLS Application-Layer Protocol Negotiation (ALPN) Protocol IDs |
| Protocol | STPT (Secure Terminal Processing Tools) |
| Identification Sequence | `0x73 0x74 0x70 0x74` (ASCII `stpt`, case-sensitive, no terminator or length byte) |
| Reference | [STPT draft-117 — TLS ALPN](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md#tls-application-layer-protocol-negotiation), §6.3 |

STPT provides authenticated remote terminal access and persistent Sessions over QUIC v1. The endpoints need to select STPT during TLS before interpreting any application stream. Both transport profiles use the same identifier. The Client offers only this protocol. The Server selects it when supported. A mismatch prevents STPT application traffic. The protected HELLO exchange negotiates the wire version and optional capabilities after Server verification.

## Archived service name draft

**Do not file.** The following form instructions and answers preserve the PL013 review. Revalidate them only if IANA recommends a service name.

Select **Service name only** and **UDP** on the [IANA form](https://www.iana.org/form/ports-services). Leave the port field blank.Leave the DCCP Service Code blank as well. Include the full URL with its fragment and the technical description with all four steps in Reference. Copy answers 1–11 into the corresponding usage fields.

| Field | Proposed value |
|---|---|
| Service name | `stpt` |
| Defined TXT keys | None. STPT defines no DNS-SD TXT keys. |
| Description | Secure remote terminal over QUIC |
| Transport | UDP only |
| Port | None requested |
| Reference | [STPT draft-117 — UDP service name](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md#service-name-and-transport-protocol-port-number), §§6.6, 9.7 |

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
7. **Port.** No number requested. Clients receive the destination port with the hostname. See the [alternatives](#service-registration-and-question-7).
8. **Development.** Experimental [draft-117](../specs_en/PROTOCOL.md), Rust Client and Server for Windows and Linux, [vectors](../specs_en/VECTORS.md) and [scenarios](../specs_en/CONFORMANCE.md). The deployed wire is `0xFF000001`. [PL006](PL006_REVIEW.md) exercised both roles on Windows loopback with isolated candidate wire 1, Baseline, a pinned raw key and method 4. A test peer implemented its own STPT exchange but shared transport and cryptographic components. [PL009](PL009_REVIEW.md) covered selected and inactive capabilities on Baseline. These results do not establish interoperability with a separate product or complete cross-platform coverage. Final approval is pending.
9. **SCTP assignment.** None requested.
10. **SCTP features.** Not applicable.
11. **Distinction.** STPT multiplexes authenticated Channels and can resume a retained Session across Connections using its own framing. It requires neither SSH nor HTTP.

## PL013

**Pre-filing review · 2026-12-27.** Checked both drafts against the IANA forms. For ALPN we verified the four octets, justification and reference. For the service name we checked UDP without a port, the TXT declaration, the exchange description and all 11 usage answers. We shortened Description to 32 characters to fit the 40-character limit.

Both [PL011 references](PL011_REVIEW.md) returned HTTP 200 without sign-in. We verified both anchors and the SHA-256 of the draft-117 source. All 22 files checked matched the pinned revision.

We checked the CSVs linked above again. No ALPN record matched STPT or the sequence `73 74 70 74`. No service name matched `stpt` exactly across any transport, ignoring case. These checks reserve neither value.

| Registry | Records | CSV SHA-256 |
|---|---:|---|
| ALPN | 60 | `17657e7abe2e82dafe7761315f632aa2f8b6211bc91c2201aceb9133ce3cd646` |
| Service Names and Port Numbers | 14553 | `08e85b238aa44e45ebff71b075ed81b07831682d620287fea6e50562580118a8` |

The applicant supplied a full name and email address for all three roles on both forms (Change Controller or Assignee, contact and submitter). The applicant confirmed authority, consent to public contact listing and willingness to accept the ICANN terms at filing. Personal details are omitted. IANA email verification is pending. This review does not authorize submission.

## Submission and release record

Follow up on ALPN in the existing IANA thread.

Record each request reference, disposition, date and public registry link independently. If a value differs from the request, review it before adoption. If registration is unavailable, document a separate deployable alternative under W3. A pending request cannot pass W3.

The [PL004 review](PL004_REVIEW.md) covers both trust modes and profiles, HELLO gating, address-bound pins and rotation proofs, explicit overrides and deployment guidance. Repeat the affected checks when the registry decisions are available. Never probe a previous port or another ALPN on failure. A new destination port needs its own trust decision. RL001 and RL004 cover program defaults and installation or migration tests.

The [PL008 registry recheck](PL008_DECISION.md#w3-disposition-and-next-decision) on 2026-12-14 confirmed the same status. W3 remains BLOCKED. The decision records the CSV digests and the conditions for reconsideration.
