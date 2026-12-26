# PL006 interoperability and requirement coverage

2026-12-14 · draft-110 · stpt 0.7.33-2 · Windows amd64 · QUIC loopback

## Scope and verdict

[W5](RELEASE_CRITERIA.md) requires traceability, independent core exchanges in each direction and checks with and without each optional selection. The [index](PL006_INDEX.md) covers the normative text. The focused exchanges below passed for candidate wire 1 with the baseline profile, pinned raw identity, method 4 and ML-DSA-65. The candidate runs only in tests. Production still enables draft `0xFF000001`.

The [focused peer](https://github.com/berbunda/stpt/blob/main/src/pl006.rs) implements its own length prefix, frame envelope, numeric fields, exporter input, signature exchange and terminal sequence. It shares Quinn, TLS setup, generic CBOR, key containers and signature primitives. It never uses the production STPT message codec, HELLO selector, proof builder or Session state machine for its side of the exchange. This tests independent STPT logic within one test binary. Cross-provider cryptography, the enhanced profile, CA paths and independent platform runs require separate evidence. See [PL005](PL005_REVIEW.md) for the draft transition.

## Core runs

Each test opens stream 0 for HELLO and authentication, then the first Client-initiated bidirectional Channel after authentication. The test shortens QUIC idle expiry to three seconds for the initial exchange. No application close initiates the loss. A 30-second harness deadline fails the test if a step stalls.

| Production role and test | Independent expectation | Observation |
|---|---|---|
| [Server](https://github.com/berbunda/stpt/blob/main/src/pl006_server.rs) · pl006_server | Sign with a newly authorized test key. Start a non-PTY command, consume its ready line and leave it waiting for input. After idle expiry authenticate again, request the old Session at the exact consumed byte count, then supply input. | PASS. Both AUTH_RESULT values were true. The same 16-byte Session ID returned with a new Attachment ID and matching offset. The retained process echoed the new line and exited with status zero. |
| [Client](https://github.com/berbunda/stpt/blob/main/src/pl006_client.rs) · pl006_client | Check the pinned key login against the expected Account and SPKI. Verify the signature over each new exporter. Require creation with null Session and the command. After loss require the assigned Session and resume offset 3. | PASS. The independent Server accepted two proofs, observed the create and reattach fields and received acknowledgements for both output segments. The Client accepted the second Attachment at offset 3. |

The Client test calls the production reattach function explicitly after observing TimedOut. It does not measure automatic retry timing or exercise interactive terminal rendering. The independent Server uses a scripted Session. The reverse direction runs a real child process.

## Selection matrix

For each ID the Client test runs four fresh Connections. It checks offered and selected, offered and declined, omitted and absent, and omitted but selected. The last case must close with error 1 and an empty reason. The Server test runs offered and omitted cases separately with a GREASE capability. Only the expected selection may appear. The reference offer for 3 includes 2. Forwarding uses a configured dynamic rule policy. All 24 Client and 12 Server HELLO exchanges passed.

| ID | Independent local expectation after a valid answer | Additional checks in the binary suite |
|---|---|---|
| 1 | Only selection installs a file Channel budget. No file may open before user authorization. | `file_channels_limit_close_and_control_independence`, `channel_open_client_role_and_missing_capabilities` |
| 2 | Retain the consent endpoint only with a valid access profile. A pending request grants no file authority. | `channel_open_client_access_requires_selected_profiles`, `access_denied_after_explicit_refusal_exchanges_fin` |
| 3 | Enable mount routing only with 2 and 3. Selection alone creates no mount. | `mount_selection_requires_both_offered_profiles`, `channel_open_mount_requires_selected_capability_3`, `mount_ready_name_kinds_and_start_order` |
| 4 | Install forwarding parameters only after selection. Rule creation still requires a grant. | `negotiation_does_not_widen_authority`, `key_can_list_but_cannot_forward_or_read_history` |
| 5 | Admit a history request to the control handler only when selected. Keep capture policy and read authorization separate. | `rh003_authenticated_native_history`, `key_can_list_but_cannot_forward_or_read_history` |
| 6 | Accept cell data in covered mode and reject it in ordinary mode. An eligible PTY must still request cover. | `rj005_negotiation_and_open`, `rj005_encoding_and_clock` |

The Client harness injects explicit offers, including mount on Windows. The production Windows Server correctly selects only 2 from the joint offer. Positive selection of 3 uses the independent Server. The [Linux FUSE checks](https://github.com/berbunda/stpt/blob/main/docs_en/RF_REVIEW.md) are prior implementation evidence. No native mount ran here. Feature-specific regression tests use their own fixtures, including draft peers. The table distinguishes negotiation from a full candidate application campaign.

## Inspection procedure

Use the [candidate scenarios](../specs_en/CONFORMANCE-1-candidate.md) and [PK003 reporting rules](../specs_en/CONFORMANCE.md#running-and-reporting). Each mark in the index identifies one occurrence in source order. The four excluded lines define terminology or refer to compliance wording. No other unindexed MUST or MUST NOT is permitted. An occurrence can govern several actions. Check each action, condition and exception in the full clause. The index lists 304 MUST and 142 MUST NOT occurrences. One test can exercise several clauses, and one clause can require multiple tests.

1. For each applicable role and profile, record the line and ordinal, setup, expected effect and scenario variant. For a conditional clause exercise the trigger and the nearest excluded case. For a limit use the boundary and one past it.
2. Follow the indicated source modules from input to decision and effect. If a scenario samples only part of the clause, inspect the remaining branches separately. Record the revision, function, branch, trace or assertion and the reason for each verdict. Missing observations remain BLOCKED. Apply N/A only with a documented reason.
3. For trust and authentication compare the pin store before and after failure and count stream opens before verification. Expect no changed pin, disclosed credential or unauthorized process. For identity-free messages inspect all emitted fields including extensions. For admission compare egress against a successful control.
4. For Sessions compare owner, process lifetime, Attachment IDs and byte counts across loss. Compare terminal state before and after interruption. For file and mount operations use sentinel objects outside the grant, inspect staged and published names after cancellation and verify no later access after revocation.
5. For forwarding observe listener and destination sockets before approval and after teardown. For history and audit use synthetic markers, inspect recipient permissions and check that denied data never reaches storage. For limits count outstanding work before, during and after cancellation. Check another authorized operation after each scoped failure.

## Reproduction

Run the first two commands in stpt-protocol and the rest in stpt. The optional detailed listing emits the complete source line for each ordinal. Use ordinary user permissions for Windows key files and native Session creation.

```text
python docs_en/check_pl006.py
python docs_en/check_pl006.py --details
cargo check --offline --locked --bin stpt
cargo test --offline --locked --bin stpt pl006
cargo test --offline --locked --bin stpt
```

The ordinary build check passed. A focused rerun passed the four PL006 tests and all twelve distinct tests named in the selection table. The full binary suite passed 361 tests with eight ignored. Ignored tests supply no evidence for this run.

Review changed lines and routing before regenerating with `--write`. The checker validates PK003 IDs and, with the sibling checkout, source paths. An unchanged index proves traceability only. Keep the W3 registry decision, W6 security review and final publication decision separate.
