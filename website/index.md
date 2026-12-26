# Secure Terminal Processing Tools

**Experimental · draft-118** &nbsp; [По-русски](ru.md) · [Identifier guide](identifiers.md)

STPT carries remote terminals over QUIC. If the network drops, the Server can keep the Session alive. The Client can authenticate again and resume output from a saved position. STPT also supports file access, TCP forwarding and Session history.

[Read the specification](../specs_en/PROTOCOL.md){ .md-button .md-button--primary }
[Rust implementation](https://github.com/berbunda/stpt){ .md-button }

## Connect two endpoints

Choose the same transport profile on both sides. Set the Server's listening port and the Client's destination port explicitly. Verify the Server identity before authenticating the user. See the [design decisions](../specs_en/DECISIONS.md) and [deployment review](../docs_en/PL004_REVIEW.md).

## Which revision applies?

[Draft-117](../specs_en/PROTOCOL.md) governs behavior if an older example disagrees. A document revision and a negotiated wire version are independent.

| Material | Origin | Use with draft-118 |
| --- | --- | --- |
| [Vectors](../specs_en/VECTORS.md) · [JSON](../specs_en/vectors.json) | draft-99 | Independent encoding examples for wire `0xFF000001`. Array order does not describe a handshake. |
| [Conformance scenarios](../specs_en/CONFORMANCE.md) · [Requirement index](../docs_en/PL006_INDEX.md) | draft-101 | Test both profiles on the draft wire. Include the updates below. |
| [Candidate scenarios](../specs_en/CONFORMANCE-1-candidate.md) · [Candidate JSON](../specs_en/vectors-1-candidate.json) | draft-109 | Isolate wire `0x00000001` tests. Keep the two corpora separate. Enable the draft only for specified transitions. |
| [Schema guide](../specs_en/SCHEMA.md) · [CDDL](../specs_en/stpt.cddl) | draft-114 | Check message structure. Use the specification for state, authorization and error handling. |

Apply these changes to both suites.

- **Draft-113** requires support for `TLS_AES_128_GCM_SHA256` in both profiles (§6.7).
- **Draft-114** permits code 7 in `REQUEST_RESULT` for a §12.6 refusal. Return the request ID and keep the Connection open (§13.2).
- **Draft-115** requires explicit UDP ports at both endpoints (§6.6). T09 and T10 check missing ports.

## Publication status

Version 1 remains [on hold](../docs_en/PL008_DECISION.md). [PK008](../docs_en/PK005_IANA.md) tracks ALPN `stpt` only. No service name or port is requested. STPT has no default port. Both endpoints require explicit ports even after registration. See the [release criteria](../docs_en/RELEASE_CRITERIA.md) and [roadmap](../docs_en/ROADMAP.md).

[Pinned draft-117 for IANA](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md) · [References and verification](../docs_en/PL011_REVIEW.md)
