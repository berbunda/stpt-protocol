# STPT protocol test vectors

[vectors.json](vectors.json) format 1 originated with draft-99 and applies to [draft-116](PROTOCOL.md)
for wire version `0xFF000001`. Each example stands alone. Array order does
not prescribe a live exchange. The bytes exclude QUIC packets and TLS.

## Encoding and decoding

Hex strings give consecutive octets, high nibble first. Preserve integers
exactly, including the 62-bit length maximum.

* `lengths` gives nine shortest QUIC encodings of payload sizes (§7.2).
  Decode the prefix alone without allocating the corresponding payload.
  The examples imply no increase in receiver limits.
* `messages` gives one positive example per assigned type (§11.3).
  Encode the CBOR array `[type, body]` using §7.4 and prepend the shortest
  QUIC length. Compare the entire result with `frame_hex`. Conversely,
  consume exactly one frame, check its length and decode its payload.
  Compare before discarding unknown fields. For example, `04821818a0`
  contains a four-byte TERMINAL_EOF payload with an empty map.
* Within `body`, an object with the sole member `hex` denotes a byte string.
  Other objects are maps with decimal integer keys, including negative
  keys. Strings are text. Arrays, integers, booleans and null retain their
  JSON meanings. JSON object order has no significance.
* `name` and `capability` describe the test. Zero denotes a core message.
  Otherwise assume the indicated capability is selected with valid
  parameters, including capability 2 when 3 is selected. Assume the
  appropriate stream, sender, permissions and phase for each example.

## Additional checks

* Ignore GREASE version `0x0A0A0A0A`, capability `0x0A0A` and unknown body
  key −1 in CLIENT_HELLO. A peer with the matching draft and file profile
  can return the supplied SERVER_HELLO.
* For AUTH_REQUEST use `authentication.exporter_hex` as the fixed 32-byte
  TLS exporter output. Construct §12.3 from the context string, exporter,
  method, Account and DER SPKI. Compare the unframed bytes with
  `signed_cbor_hex`. Verify field 3 using field 2 and pure ML-DSA-65 with
  empty context. Expect success. Check the §9.2 fingerprint against
  `fingerprint`. Rebuild with `wrong_exporter_hex` and expect signature
  failure with the unchanged proof. This tests binding independently of
  Account authorization.
* FILE_REQUEST reads a POSIX path ending in byte `ff`. FILE_ENTRIES
  illustrates a separate directory listing. FILE_END field 3 and ACCESS_END
  field 1 contain the raw BLAKE3 digest of `616263`. ACCESS_DENIED
  illustrates the refusal branch. MOUNT_REPLY answers the stat call.
  FORWARD_READY assumes a local rule.
* TERMINAL_CELL assumes a covered writable PTY. Check the 265-byte frame,
  deliver only `616263` and advance the data offset by three.

## Rejections

Each of the 24 `rejections` rows supplies input bytes and the expected
§13.2 error class 1 (PROTOCOL_VIOLATION). Apply the rule in `section`
at its own layer. A valid CBOR item may still fail message validation or
state checks. For the two `fin-` cases, deliver FIN immediately after the
last supplied byte on the control stream. For other cases provide just
the indicated frame. `PJ005` refers to the keystroke timing section.

| Context | Initial state |
|---|---|
| Empty string | Apply the indicated rule with other preconditions satisfied. Use the control stream for framing errors. |
| `CLIENT_HELLO` | The Client sent the positive offer and awaits selection. |
| `FILE_ACCEPTED` | The Client awaits the first data at offset zero after the supplied read acceptance. |
| `flow` | A flow opener awaits FORWARD_CONNECTED under a live rule. |
| `no-capability-5` | Authenticated control stream without session history. |
| `covered` | Data phase of a covered PTY Attachment with capability 6 selected. |

The examples omit encodings for which §7.4 leaves rejection optional.
They do not establish full conformance or interoperability.
