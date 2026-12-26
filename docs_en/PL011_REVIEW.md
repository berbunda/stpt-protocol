# PL011 — public specification for IANA

**Verified 2026-12-27.** Use the English [STPT Protocol Specification, draft-117](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md) for both [PK007 applications](PK005_IANA.md). The [IANA Considerations](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md#iana-considerations) cover two independent registrations. Copy the corresponding link from the table into each Reference field.

| Request | Reference | Scope |
| --- | --- | --- |
| TLS ALPN | [STPT application protocol](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md#tls-application-layer-protocol-negotiation) | §6.3, `stpt` (hex `73 74 70 74`) |
| UDP service name | [STPT service](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md#service-name-and-transport-protocol-port-number) | §§6.6 and 9.7, `stpt` for UDP only. No port number requested. |

## Revision and verification

- Public commit [`64387328affd71705cc25462665d9ff9bd1c9338`](https://github.com/berbunda/stpt-protocol/commit/64387328affd71705cc25462665d9ff9bd1c9338).
- SHA-256 of the [English source file](https://raw.githubusercontent.com/berbunda/stpt-protocol/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md) as stored in Git, with LF line endings and no conversion.
  `0e363ea4ab09eebee41efc0ec184ddb72f4f0bfabf5878da41be5aaefbb33d15`
- Both references returned HTTP 200 without sign-in. The rendered document contained the IANA heading and both target anchors. It identified draft-117 and specified the four ALPN bytes and the service name without a port.
- The English specification, [Russian translation](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_ru/PROTOCOL-RU.md) and all 20 distinct repository files linked directly from the English text were publicly readable. Their bytes matched the pinned Git objects. These include the [schema](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/stpt.cddl), [draft vectors](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/vectors.json) and [candidate vectors](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/vectors-1-candidate.json).

## Before filing

The documentation site follows main. Keep the full commit ID and the appropriate fragment in each application. For PL013, open each link without signing in, check the selected heading, and compare the raw file digest with the value above. For changes, check both references and apply the [IANA notification policy](PK005_IANA.md#when-to-notify-iana) to each request separately. A historical copy of the application notes in the pinned tree predates this record.

The wire version remains `0xFF000001`. [PK007](PK005_IANA.md) tracks filing status. [W3](RELEASE_CRITERIA.md) and the [PL008 hold](PL008_DECISION.md) remain in effect.
