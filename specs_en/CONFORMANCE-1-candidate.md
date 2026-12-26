# STPT wire version 1 candidate scenarios

This suite originated with draft-109. Use [draft-117](PROTOCOL.md) with isolated peers only. D denotes the deployed draft `0xFF000001` and F the proposed final `0x00000001`. Use F alone by default in this suite. Enable D only where a case specifies it. These tests confer no allocation or deployment permission.

## Applying PK003

Run all [PK003 scenarios](CONFORMANCE.md) with their original IDs, roles, capability conditions, observations and reporting rules. Apply the following changes for F. Follow draft-117 if an earlier expectation conflicts with it.

- T01–T03. Configure an explicit UDP destination. Use exactly `stpt` for both profiles and trust modes. Repeat a full TLS handshake on reconnect without PSK or early data. After admission, missing common ALPN ends the handshake with QUIC error `0x0178` before HELLO. Keep the admission silence cases separate.
- T04–T06. Bind trust and rotation to the public host and effective UDP port. A verification-only probe checks ALPN and identity without HELLO. On a normal trusted Connection exchange HELLO on stream 0 before fresh authentication. Reattach requires a new authenticated Connection.
- T07. Run each row below twice, first against the Client under test, then against the Server under test. Record offered order, enabled sets, selected value or Connection error, authentication and any retry. The controlled Server supplies the expected result independently. The controlled Client checks the actual selection.
- T08. Keep version and capability checks independent. Accept an unknown body key and ignore unknown capability offers. Reject an unoffered capability selection and messages requiring an inactive capability at Connection scope.
- W01. Substitute [candidate frames](vectors-1-candidate.json) for the draft JSON in [PK002](VECTORS.md). Use F for the matching peer. In `unoffered-version` the saved offer contains GREASE and F, and the reply selects D. Retain the framing, splitting, coalescing, state and error checks. W02–W05 retain their original scope.

## T07 transition matrix

Ignore GREASE in the offer when reading the table. On success check SERVER_HELLO, then verify method 4 with the new Connection's exporter and require a successful AUTH_RESULT. Error 3 means VERSION_NEGOTIATION_FAILED. Stop before authentication and do not retry with a different list.

| Case | Client | Server | Result |
|---|---|---|---|
| V01 | D | D | D |
| V02 | F | F | F |
| V03 | D | F | Error 3 |
| V04 | F | D | Error 3 |
| V05 | D, F | F, D | F |
| V06 | F, D | D, F | F |
| V07 | F, D | D | D |
| V08 | D, F | D | D |
| V09 | F | D, F | F |
| V10 | D | D, F | D |

V07 and V08 select D on the first attempt. Separately return error 3 to an F, D offer and observe that the Client does not reconnect with D.

Use X = 2 as a synthetic deprecated version excluded from local policy. This assigns no meaning to 2 on the wire. Never offer X locally. Send X, zero, GREASE and reserved `0x80000000` from a controlled peer. Ignore those offers and select F if present and enabled, otherwise close with error 3. Test GREASE before and after F.

Force the Server to select an unoffered version, X, zero, reflected GREASE or a reserved value. Require PROTOCOL_VIOLATION (Connection error 1) before AUTH_REQUEST. A stale offer cannot authorize a disabled selection. In either HELLO a version of `0x100000000` also gives error 1, even if the offer includes D. Use empty pre-authentication close reasons.
