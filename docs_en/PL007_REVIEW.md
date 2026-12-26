# PL007 security and interoperability review

2026-12-14 · reviewer Codex · [W6](RELEASE_CRITERIA.md) · draft-111 · stpt 0.7.33-3 · Windows amd64

**Disposition.** The two active transport profiles passed the focused wire checks in both roles. One post-admission ALPN failure was hidden by the Server. The implementation now reports it and the regression passes. No new wire value or algorithm is needed. The review leaves an availability risk under §13.5 for RL003. Do not treat this review as approval of a frozen release. Recheck affected rows against the actual artifacts in PL008. W3 remains open.

## Admission and negotiation

The previous listener released output only on successful ALPN. A complete ClientHello with a usable hybrid share but no common token caused a local TLS error while the Client waited. The former missing-ALPN regression explicitly expected silence. That behavior violated §6.3 and [RFC 9001 §8.1](https://www.rfc-editor.org/rfc/rfc9001.html#section-8.1).

In the pinned rustls 0.23.48 Server, `emit_server_hello` completes the hybrid exchange before `emit_encrypted_extensions` calls `process_common` for ALPN. The public listener now allows the local TLS alert 120 to release the pending QUIC close. The vendored Quinn 0.11.12 hook defaults off. Peer close codes, SNI, missing shares and all other failures cannot open this path. Recheck this ordering before changing either dependency. An earlier ALPN decision would require separate evidence of share acceptance.

| Run | Result on each profile |
|---|---|
| `pl007_alpn_close` | PASS. With a matching share, missing ALPN and a disjoint list each produced local transport error 0x0178 and the same close at the Client. No STPT Connection was established. |
| `pl007_partial_initial` | PASS. A UDP relay delivered the first fragment twice and held the rest for 100 ms. No Server datagram arrived before release. Both peers then completed the handshake on that path. |
| `classical_client_receives_no_udp_datagram`, `incompatible_hybrid_profiles_are_silent`, `incompatible_server_signatures_are_silent` | PASS. Includes fragmented offers, a listed group without its share, simultaneous ALPN mismatch, wrong ML-DSA scheme and Ed25519. The observation includes a 300 ms drain after rejection. |
| `transport_groups_and_suites`, `pl007_flights` | PASS. One group per configured profile, both allowed suites separately, matching raw Server key, ALPN `stpt`. AES-128 negotiation fails in the TLS test. QUIC v1 Initial protection remains separate. |

These are local observations with finite deadlines. They do not prove silence for every packet ordering. Apply [PL004](PL004_REVIEW.md) with the corrected ALPN outcome. The prior PL004 run covered rejection only.

## Draft-113 update · 2026-12-16

STPT 0.7.33-4 on Windows amd64 passed all 21 TLS and QUIC tests. This supersedes the AES-128 rejection result above. Both profiles negotiated each of the three suites. The TLS test isolated each suite. The QUIC fixture offered all three with the tested suite first and checked the negotiated suite in the rustls exchange. Client Initial sizes were 1364 bytes for baseline and 1813 for enhanced, four bytes above the single-suite measurements below. For AES-128-GCM the remaining three lengths matched the ChaCha20-Poly1305 row for each profile. The relay again observed two datagrams totalling 2400 bytes per profile before any response.

## Handshake sizes (draft-111)

The [test](https://github.com/berbunda/stpt/blob/main/src/pl007.rs) first connected real QUIC endpoints. It then measured rustls QUIC CRYPTO plaintext with the same profile, one Client suite, localhost SNI, empty transport parameter payloads and raw Server identity. Values are bytes per direction and encryption level. They exclude UDP and QUIC overhead, padding, retransmissions and certificate chains.

| Group and Server proof | Suite | Client Initial | Server Initial | Server Handshake | Client Handshake |
|---|---|---:|---:|---:|---:|
| X25519MLKEM768 / ML-DSA-65 | AES-256-GCM | 1360 | 1178 | 5386 | 52 |
| X25519MLKEM768 / ML-DSA-65 | ChaCha20-Poly1305 | 1360 | 1178 | 5370 | 36 |
| SecP384r1MLKEM1024 / ML-DSA-87 | AES-256-GCM | 1809 | 1723 | 7344 | 52 |
| SecP384r1MLKEM1024 / ML-DSA-87 | ChaCha20-Poly1305 | 1809 | 1723 | 7328 | 36 |

In the separate relay run with ordinary Client configuration, each Client sent two datagrams totalling 2400 UDP payload bytes before any response. The relay's replay is excluded. Both first flights therefore progress without an ACK for a partial ClientHello. Recheck this property with longer names, new extensions or larger shares. A first flight that depends on an early ACK would deadlock under §6.2.

The 16 KiB test budget applies to each measured raw-key block. Locked quinn-proto 0.11.19 uses a 16 KiB CRYPTO reassembly window. [RFC 9000 §7.5](https://www.rfc-editor.org/rfc/rfc9000.html#section-7.5) requires at least 4096 bytes of out-of-order buffering. Neither number caps an ordered handshake. On a normal unvalidated path with 2400 received bytes the initial [threefold allowance](https://www.rfc-editor.org/rfc/rfc9000.html#section-8.1) is 7200 bytes. The enhanced Server flight already exceeds that in plaintext. Allow further Client packets or address validation before completing the response. Never bypass amplification accounting or require the entire Server flight in one send.

Configured chains are limited by `src/pki.rs` to four certificates and 48 KiB total DER. The two OpenSSL tests exercised actual issuance, grants and revocation. They did not measure maximum-length chains under reordering. A method 5 user chain is sent after TLS and belongs to the authentication message budget.

## Threats, evidence and residual risk

| Boundary | Review evidence and required response | Residual risk and mitigation |
|---|---|---|
| Downgrade and identity migration | [PL005](PL005_REVIEW.md) and the repeated binary tests cover no-overlap, stale selections, fresh proof and loss. The trust integration suite checks explicit profile migration, changed keys, signed rotation and live successor verification. Preserve destination, port, profile and full TLS authentication on reconnect. | An unverified first contact can pin an impostor. Verify fingerprints independently or provision CA policy. After compromise recover trust out of band. Never carry grants to a new key implicitly. |
| Account and process isolation | [PL006](PL006_REVIEW.md), ownership tests and [RJ004](https://github.com/berbunda/stpt/blob/main/docs_en/RJ004_REVIEW.md) cover reauthentication, retained Sessions and foreign Account denial. Recheck ownership and operation rights after loss. | A compromised kernel or administrator controls local data. Keep transport, signer and Session authority separate. Stop existing Connections for immediate policy withdrawal. |
| Consent, revocation and forwarding | `client_refuses_stale_target_and_revokes_at_each_deadline`, `access_start_after_cancellation_requires_new_consent` and [RF](https://github.com/berbunda/stpt/blob/main/docs_en/RF_REVIEW.md) cover target lifetime. Authority ends with the bound Attachment. Forwarding rules have Connection lifetime. | Loss detection takes time. Previously delivered bytes cannot be recalled. Revoke locally, require fresh consent and restrict listener exposure and targets. Protect external TCP legs separately. |
| Rendering and observation | [RJ003](https://github.com/berbunda/stpt/blob/main/docs_en/RJ003_REVIEW.md) covers hostile controls and restoration. [RJ005](https://github.com/berbunda/stpt/blob/main/docs_en/RJ005_REVIEW.md) covers negotiated PTY cells. Preserve filter state across replay. | Output can mislead a human. Keep approval outside the remote terminal. Cover exposes duration and control events. Do not claim traffic anonymity. |
| Audit and private data | The repeated RH001–RH003 native tests and [RH review](https://github.com/berbunda/stpt/blob/main/docs_en/RH_REVIEW.md) distinguish mandatory admission, recording and history. Deny protected effects on mandatory audit failure and preserve cleanup. | Recordings and command history can contain secrets. Restrict readers and retention. Suppress input capture on uncertain echo state and exclude credentials and proofs from diagnostics. |
| Resource exhaustion | §13.3 deadlines, file worker limits and forwarding budgets bound distinct work. The separate signer uses a queue of 16 and a three-second reply deadline. An expired caller does not prove that the underlying job stopped. | Slow Initials, repeated valid handshakes and shared-source contention remain possible. Apply the controls below and repeat saturation and recovery under A3. |

**Open implementation finding for RL003.** In both `server::serve` and the public relay in `transport_process.rs`, acceptance dispatches a task per Incoming. The pending queue inside Quinn does not cap already dispatched work. The 60 s QUIC idle timeout, 10 s HELLO deadline after TLS and 60 s authentication deadline after establishment do not supply a global or per-source pre-authentication quota. No such application quota or under-load post-admission Retry was demonstrated. These are §13.5 SHOULD deviations. Early Retry would violate silence, and delayed Retry cannot save the initial share processing. Shared NAT addresses complicate quotas. Neither consideration removes the availability risk.

For exposed deployments use upstream rate limits and resource isolation. Before program approval, bound outstanding work globally and by source in both modes or document a tested equivalent. Exercise the final slot, refusal, cancellation, expiry and recovery with a concurrent legitimate peer. Check signer saturation and partial handshakes separately. Preserve silence before admission and account for queued work until release. This remains open for A3. It changes no interoperable wire requirement.

## Independent primitives

Rebuilt and ran the offline [RK008 driver](https://github.com/berbunda/stpt/blob/main/tools/rk008/main.go) on Windows amd64 with Go 1.27.4 and cached static liboqs 0.17.0. All pinned inputs passed. For each of ML-KEM-768 and -1024 the run covered 25 key generations, 25 encapsulations and 25 exchange and rejection checks. Each of ML-DSA-44, -65 and -87 passed three valid and twelve invalid cases plus both signing directions and mutations. Both verifiers accepted PK002 method 4 and rejected the wrong exporter.

The 145 ACVP cases exclude the extra exchanges. Deterministic encapsulation replay uses liboqs alone. [PK006](../specs_en/DECISIONS.md#60-liboqs-evaluation-pk006) excludes AWS-LC as an independent third implementation because of shared ancestry. Carry forward the [Debian RK008 evidence](https://github.com/berbunda/stpt/blob/main/docs_en/RK008_REVIEW.md) for unchanged primitives only. These results establish neither independent hybrid TLS stacks nor side-channel resistance. HQC and dual signatures remain outside the selected profiles.

## Reproduction and revision

Program working tree based on 110deec, protocol working tree based on 2c93a67. Both include preceding uncommitted candidate work. Run in stpt with normal Windows user permissions. Use OpenSSL with ML-DSA support (4.1.1 here) and the pinned offline RK008 setup linked above.

```text
cargo check --offline --locked --bin stpt
cargo test --offline --locked --bin stpt pl007 -- --nocapture
cargo test --offline --locked --bin stpt
cargo test --offline --locked --test trust
cargo test --offline --locked --test certificates -- --ignored --test-threads=1
go run tools/rk008/main.go target/rk008 tests/data/pk002.json
```

Build passed. The full binary run passed 363 tests including three PL007 tests, with eight ignored. Seven trust tests and two explicitly enabled certificate tests passed separately. Prior platform reviews above establish historical coverage only. RL002 and RL003 still need the frozen builds.

SHA-256 over LF-normalized program inputs

| File | Digest |
|---|---|
| src/pl007.rs | `1f3dcd42e7ef16951441ee0be22298346857b9c9431e83a2de5f070cd3af32cf` |
| src/quic.rs | `d19fdb76b81352810a4649dee635abcb0cad5a800e4f874e1a88487e8bab77a1` |
| src/tls.rs | `e0d2125c758f138b22a373d578b100c82de9fea52bec97bc876ef234f5ec064f` |
| vendor/quinn/src/connection.rs | `79feb1e21c6a4cedd7889cd06023ece9123fd986acca5a97aadd56c42561c608` |
| vendor/quinn/src/runtime.rs | `713e85522b5146ae1fb3a99e2539ab3d1186d6a1c9451d4d5d51106da403bc10` |
| Cargo.lock | `dadf224b08cd5202ff0b5e47d9a4578b43c4ae02465a918aa88edea67f7e912c` |
