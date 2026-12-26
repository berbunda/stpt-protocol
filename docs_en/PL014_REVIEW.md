# PL014 — independent implementation and IANA readiness
**2026-12-26 update.** PL016 and PL012 addressed the findings below. [PK007](PK005_IANA.md) supersedes the earlier port proposal. [PL011](PL011_REVIEW.md) verified the public references on 2026-12-27. W3 remains open.


2026-12-23 · [draft-115](../specs_en/PROTOCOL.md) · Documentation review complete. The core exchange can be traced through the specification. Resolve the publication issues below before PL011. PK005, W3 and the PL008 hold remain open.

## Reading the protocol without the Rust implementation

| Implementation question | Where to look and what to check |
|---|---|
| Which version and endpoint? | §§5, 6.6, 9.7 and 11.1. Use the configured port and draft wire `0xFF000001`. Reserve `0x00000001` for isolated candidate tests. A specification revision does not select a wire version. |
| What happens before the first frame? | §§6, 8.1 and 9–10. Select the profile locally, verify ALPN and Server identity, then open stream 0 with CLIENT_HELLO. A verification-only probe opens no stream. Admission silence precedes normal error handling. |
| How are messages interpreted? | §§0.2, 7–8, 11–13 and the [schema guide](../specs_en/SCHEMA.md). Check framing, direction, phase, negotiation and authorization separately. For example, a §12.6 refusal may return code 7 with the request ID. Code 10 in REQUEST_RESULT violates §13.2. |
| How does a Session survive? | §§12, 14 and 15.5–15.12. Distinguish path migration from a new Connection. After loss, verify the destination again, authenticate and request reattachment with the replay position. Retention and ownership still apply. |
| What changes with optional features? | §§11.2, 16–19 and Security Considerations. Check selection and dependencies before opening Channels, local consent and revocation for Client files, forwarding lifetime, history access and cover eligibility. See [PL009](PL009_REVIEW.md) for the observed cases. |

## Publication findings

1. **Identify the applicable revision (PL016).** [Vectors](../specs_en/VECTORS.md) name draft-99, [scenarios](../specs_en/CONFORMANCE.md) draft-101 and the [candidate suite](../specs_en/CONFORMANCE-1-candidate.md) draft-109. Their links open the current text. The candidate suite even gives draft-109 precedence over earlier expectations. The CDDL and guide identify draft-114. Preserve historical origins and add an applicability table for the published revision. Explain the suite requirement in draft-113, request scope in draft-114 and port rule in draft-115. Keep the two wire corpora separate.
2. **Cover missing configuration (PL016).** The [index](PL006_INDEX.md) routes L196.1 and L197.1 to T04/T05. Those scenarios test trust and rotation. Neither exercises missing ports. Add a Client case without a destination port and a Server case without a listener port. Expect configuration failure before connect or bind, with no attempt on 843. Repeat with explicit ports as a positive control. Preserve the existing scenario IDs.
3. **Separate rules from examples (PL015).** §16 opens with program versions and platform history. Label implementation notes consistently. Add a short ordered example from HELLO through reattachment. The vector array places CHANNEL_OPEN before AUTH_REQUEST and consists of independent samples. Use §10 and §§12–15 for ordering. Preserve section numbers and distinguish normative dependencies from background references.

## Registration findings

- **ALPN.** §6.3 gives the proposed name, bytes, selection and failure behavior. Put the protocol name, identifier and stable specification reference together in PL015. Check unauthenticated access to the pinned reference and its linked files in PL011. [RFC 7301 §6](https://www.rfc-editor.org/rfc/rfc7301.html#section-6)
- **Service and UDP.** The [application draft](PK005_IANA.md) describes unicast, broadcast and multicast. Explicitly address IP anycast for the STPT listener in PL012. Forwarding rules in §18 concern another endpoint. Include a self-contained message sequence, development status and the UDP traffic controls. If requesting a number, explain why distributing a configured port or using discovery is inadequate. If that case is weak, evaluate a name-only request and document the alternative under W3 before changing PK005. [RFC 6335 §§8.1.1–8.1.2](https://www.rfc-editor.org/rfc/rfc6335.html#section-8.1.1) and [IANA form](https://www.iana.org/form/ports-services)

## Reproduction and limits

From the protocol repository run `python docs_en/check_pl006.py`, then `python docs_en/check_pl003.py PATH_TO_CDDL` with and without `--candidate`. The index matched 446 occurrences on 243 lines. Each corpus passed 40 messages, one signing input, eight structural rejections, six contextual matches and 84 probes. Local Markdown file targets in README and the English specification set resolved. These checks cover files and examples. A fresh independent implementation, live interoperability, published anchors and registry approval remain unverified by this review.
