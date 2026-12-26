# PL004 — deploying STPT across endpoint changes
**2026-12-26 · draft-117.** [PK007](PK005_IANA.md) replaces PK005 for the next W3 review. Resolve ALPN and the UDP service name only. Keep explicit ports for both profiles. The earlier assessment below does not approve a release.


Reviewed 2026-12-14 against draft-107. [Draft-108 §§6, 8–10 and 15.12](../specs_en/PROTOCOL.md) apply the [PK005 policy](PK005_IANA.md) to normal sessions, reconnects and key verification. The reconciliation is complete for the proposed values. [W3](RELEASE_CRITERIA.md) remains blocked on the two registry outcomes or a separately approved alternative. Recheck this document and the tests after either value changes.

## What identifies the destination

Use the configured public host and effective destination UDP port for every trust operation. The listener's local address may differ. For example, if a gateway forwards public port P to internal port Q, use `terminal.example.org:P` in the Client, trust policy and rotation proof, and Q in the Server listener. Substitute numeric ports throughout.

| Change | Client action | State to preserve |
|---|---|---|
| DNS answer, local source port or QUIC path changes | Keep the original trust address. A new Connection repeats ALPN and authentication. A migrated path continues the existing Connection. | Pin or CA selection, reference name, profile |
| Explicit port equals a previously effective default | Use the same canonical host and port. | Existing trust entry |
| Different port, alias or IP literal | Treat as a separate destination. Enroll the raw key or explicitly provision the CA policy there. | Old entry and its policy, even for the same key |
| New key, same address and profile | Use §9.4 for planned raw-key rotation. In CA mode revalidate the chain, leaf, time, name and revocation. | Old raw pin until the atomic update succeeds. A changed SPKI invalidates continuity for identity-bound operations. |
| New profile or compromised raw key | Independently verify the replacement. Use explicit migration for an existing pin. | Previous pin on failed verification. Never restore a retired key. |
| Revised ALPN only | Upgrade both peers explicitly. Validate the required token before using existing address-bound trust. | Same trust address and proof encoding. No retry with a previous token. |

Both profiles use only `stpt`. Baseline requires X25519MLKEM768 and ML-DSA-65. Enhanced requires SecP384r1MLKEM1024 and ML-DSA-87. In either trust mode the configured profile is fixed before TLS. Apply silent admission before ALPN rejection. An admitted handshake without a negotiated application protocol closes with QUIC error 0x0178 under [RFC 9001 §8.1](https://www.rfc-editor.org/rfc/rfc9001.html#section-8.1). Successful key rotation or migration probes close without HELLO. Ordinary logins proceed to HELLO only after verification.

## Operator procedure

These are command templates for STPT 0.7.33-0. Replace uppercase placeholders before use. Version 0.7.33-0 inferred UDP 843. From 0.7.33-23 a port is required. Always specify the ports in candidate tests. Use `[IPv6]:PORT` for literals.

1. Inventory explicit and implicit destinations, trust entries (`stpt trust list`), CA maps, independently configured fingerprints, automation and reconnect settings. Record the previous effective ports before upgrading. Keep existing explicit overrides. Do not select a new destination because an old one times out.
2. Set `listen = "LISTEN_IP:LOCAL_PORT"` in the Server configuration. Set the same `transport_profile` on both sides. Check service arguments, UDP firewall and gateway mappings. Limit exposure to the intended interfaces and sources. Schedule restarts because the reference Server loses in-memory Sessions on restart. A port change cannot transfer a live Session to another Server.
3. Use one of the trust procedures below for the public address. Test a new authenticated connection with `stpt sessions ACCOUNT@HOST:PORT` before updating unattended clients. A failed check must leave the previous address usable under its original policy. Never remove a pin merely to suppress a mismatch.
4. Update service checks, documentation and clients explicitly. Retire the old listener and firewall rules after the transition. A rollback is an explicit operator action to a separately verified address with a still-valid identity. Revoke obsolete trust deliberately. Never replay pending input, file operations or consent on the replacement connection.

### Raw keys

Obtain the complete fingerprint through an independent trusted channel. For first enrollment at a new destination use:

```text
stpt server --config SERVER_CONFIG --fingerprint
stpt sessions ACCOUNT@HOST:PORT --fingerprint SHA256:FULL_FINGERPRINT
```

Run the first command on the Server and the second on the Client. Verify the actual configured identity path before generating or distributing a fingerprint.

For planned rotation at an already enrolled address, issue a separate proof for each public host and port while the predecessor is available. Switch to the successor and verify it live from each Client.

```text
stpt rotation-proof HOST:PORT --old-key OLD_PATH --new-key NEW_PATH
stpt trust rotate HOST:PORT PROOF
```

The proof covers the canonical address and both SPKIs. It cannot enroll a new port. If both key and port change, enroll the independently verified successor at the new address. For an existing pin requiring independent recovery use `stpt trust migrate HOST:PORT --fingerprint SHA256:FULL_FINGERPRINT` with the target profile. Update any separate fingerprint constraint after verification.

### Organizational CA

Add the exact destination to the Client configuration before use. The following strings are templates.

```toml
[server_ca]
"HOST:PORT" = "PATH_TO_ANCHOR_AND_CRLS"
```

Check the configured chain using `stpt cert check SERVER_CHAIN --server HOST:PORT --config CLIENT_CONFIG`, then test the live endpoint. The original host supplies the DNS-ID or IP-ID. The port selects local policy. Require current CRLs and the profile-bound leaf. Do not use raw-key rotation for CA addresses. Resolve conflicting raw pins only as part of an independently authorized trust-mode change. A missing map entry can select raw-key mode in current draft software. Validate the effective configuration before launch.

## Verification record

Windows amd64, STPT 0.7.33-0, OpenSSL 4.1.1. Run in the program repository with test directories protected by normal Windows ACLs.

```text
cargo test --offline --locked --bin stpt -- destination::tests trust::tests quic::tests tls::tests config::tests::transport_profiles
cargo test --offline --locked --test trust
cargo test --offline --locked --test certificates -- --ignored organizational_ca_login_and_revocation
```

| Exercise | Result |
|---|---|
| Destination normalization, profile configuration, trust store, QUIC and TLS including missing and different ALPN | 32 passed |
| Trust integration including rotation on both profiles, replay, stale pins and successor verification | 7 passed |
| Organizational CA login, wrong name, fingerprint mismatch, conflicting raw pin and revocation | 1 passed on baseline |
| Two simultaneous loopback ports for the same host and raw key | Passed independently on baseline and enhanced |
| Two simultaneous loopback ports for the same X.509 leaf | Passed independently on baseline and enhanced |

The sandbox changed Windows file permissions and initially prevented the integration tests from running correctly. Both suites passed outside it with the original permission checks enabled.

For the two-port exercise use the disposable keys and configurations produced by the trust tests. Use a fresh Client store per profile. Run two loopback listeners A and B on distinct UDP ports with the same predecessor. Enroll A. A noninteractive login to B without a fingerprint failed and left the store byte-for-byte unchanged. Enroll B independently, then restart B with the successor. A proof signed for A failed at B with both pins unchanged. A proof for B succeeded. Both logins succeeded afterwards and A retained its original entry.

For the CA variant, issue a temporary Server certificate for IP 127.0.0.1 with the profile-specific key and a test Ed25519 issuer. Supply a current empty CRL. Use the same chain on both listeners and authorize the test user by key. Configure only A in `server_ca`. A succeeded and B did not authenticate. The first 15-second harness limit was too short. Both profiles completed with a 90-second limit per command. Configure A and B explicitly and repeat. Both succeeded without creating `known_servers`. This checks address separation. It does not establish immediate local rejection of a missing policy. Test that separately where CA mode is required.

The ALPN tests exercise rejection. The vendored rustls Client and Server handshake code checks for missing negotiation. The [PL007 review](PL007_REVIEW.md) subsequently found and corrected suppression of the post-admission alert and verified 0x0178 at the Client. Repeat the alert and verification-only probe checks on the frozen candidate.

These results cover current draft behavior. A changed ALPN, translated deployments, missing-port rejection in candidate binaries and cross-platform upgrades still need candidate evidence. RL001 and RL004 must check CLI and configuration defaults, saved targets, Windows service settings, Debian package configuration and smoke tests, firewall guidance, upgrade and rollback. PL005–PL007 cover candidate scenarios, interoperability and security.
