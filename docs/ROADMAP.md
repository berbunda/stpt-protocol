This document answers for questions:"In which order is the STPT protocol specified?"
Protocol track (P) of the roadmap (RULES.md §1.4). The realisation track (R) is in `stpt/docs/ROADMAP.md`.
An item is completed when its part of specs\PROTOCOL.md is written and its questions in specs\DECISIONS.md are decided.

# 1	Tier PA — Foundation
- [x] PA001  terminology and concept model ✅ 2026-10-11
- [x] PA002  state model and responsibility boundaries ✅ 2026-10-11
- [x] PA003  conformance language, specification and wire protocol versioning ✅ 2026-10-11

# 2	Tier PB — Transport / Connection Establishment
- [x] PB001  QUIC / TLS 1.3 profile: ALPN, SNI/ECH, 0-RTT policy ✅ 2026-10-11
- [x] PB002  default port ✅ 2026-10-11
- [x] PB003  message encoding and framing (CBOR / CDDL) ✅ 2026-10-11
- [x] PB004  control stream ✅ 2026-10-11
- [x] PB005  server identity and first-contact trust ✅ 2026-10-11
- [x] PB006  HELLO and handshake sequence ✅ 2026-10-11
- [x] PB007  version and capability negotiation, extension rules ✅ 2026-10-11
- [x] PB008  user authentication with channel binding ✅ 2026-10-11
- [x] PB009  errors, timeouts, resource limits ✅ 2026-10-11
- [x] PB011  require hybrid key exchange for every Connection ➕ 2026-12-12 ✅ 2026-12-12
- [x] PB012  require silent UDP rejection of classical-only peers ➕ 2026-12-12 ✅ 2026-12-12
- [x] PB013  define hybrid profile selection, traffic suites and downgrade protection (§6.7) ➕ 2026-12-12 ✅ 2026-12-12
- [ ] PB014  evaluate additional hybrid KEMs and TLS size limits, including NTS-KEM successors ➕ 2026-12-12
- [ ] PB015  evaluate FrodoKEM hybrids against QUIC flight limits and silent admission ➕ 2026-12-12
- [ ] PB016  assess Classic McEliece (NTS-KEM lineage) against TLS key share limits ➕ 2026-12-12
- [ ] PB017  assess BIKE hybrid key exchange, decoding failures and timing resistance ➕ 2026-12-12
- [ ] PB018  compare NTRU KEM parameter sets and hybrid TLS interoperability ➕ 2026-12-12
- [ ] PB019  evaluate adding HQC alongside ML-KEM in hybrid TLS key exchange to diversify cryptographic assumptions (PB010) ➕ 2026-12-13

# 3	Tier PC — Terminal Channel
- [x] PC001  terminal stream ✅ 2026-10-13
- [x] PC002  PTY parameters: terminal type, size, environment ✅ 2026-10-13
- [x] PC003  terminal I/O ✅ 2026-10-13
- [x] PC004  terminal resize ✅ 2026-10-13
- [x] PC005  signals ✅ 2026-10-13
- [x] PC006  exit status and channel close ✅ 2026-10-13

# 4	Tier PD — Session Model
- [x] PD001  Session ID and ownership ✅ 2026-10-13
- [x] PD002  Session lifecycle: create, detach, terminate ✅ 2026-10-13
- [x] PD003  attach authorization, concurrent attachments ✅ 2026-10-13
- [x] PD004  session list ✅ 2026-10-13
- [x] PD005  reattach after Connection loss vs connection migration ✅ 2026-10-13

# 5	Tier PE — File Transfer
- [x] PE001  file transfer Channel ➕ 2026-10-13 ✅ 2026-11-08
- [x] PE002  file operations: transfer and management, with the Account's permissions ➕ 2026-10-13 ✅ 2026-11-17
- [x] PE003  data transfer: chunking, integrity, large files ➕ 2026-10-13 ✅ 2026-11-17
- [x] PE004  resume of interrupted transfers ➕ 2026-10-13 ✅ 2026-11-17
- [x] PE005  file metadata and paths across platforms ➕ 2026-10-13 ✅ 2026-11-17

# 6	Tier PF — Client-side File Access
- [x] PF001  trust model and permission grants ➕ 2026-10-13 ✅ 2026-11-24
- [x] PF002  requests from inside a Session to the Client ➕ 2026-10-13 ✅ 2026-11-24
- [x] PF003  Server-opened Channel for client file access ➕ 2026-10-13 ✅ 2026-11-24
- [x] PF004  client directory mount: explicit consent, unmount on detach or Session end ➕ 2026-10-13 ✅ 2026-11-24

Tier PF scenario review completed ✅ 2026-11-24 in draft-54. See [scenarios and outcomes](PF_REVIEW.md).

# 7	Tier PG — Port Forwarding
- [x] PG001  local forwarding; binding to Connection or Session ➕ 2026-10-13 ✅ 2026-11-25
- [x] PG002  remote forwarding ➕ 2026-10-13 ✅ 2026-11-25
- [x] PG003  dynamic forwarding (SOCKS) ➕ 2026-10-13 ✅ 2026-11-25
- [x] PG004  Server forwarding policy ➕ 2026-10-13 ✅ 2026-11-25

Tier PG scenario review completed ✅ 2026-11-25 in draft-59. See [acceptance scenarios and specification review](PG_REVIEW.md). Program implementation remains RG001–RG004.

# 8	Tier PH — Audit
- [x] PH001  audit events ➕ 2026-10-13 ✅ 2026-11-27
- [x] PH002  terminal I/O recording ➕ 2026-10-13 ✅ 2026-11-27
- [x] PH003  Session command history ➕ 2026-10-13 ✅ 2026-11-27
- [x] PH004  protection of audit records ➕ 2026-10-13 ✅ 2026-11-27

Tier PH scenario review completed ✅ 2026-11-27 in draft-64. See [RH001–RH003 acceptance scenarios](PH_REVIEW.md).

# 9	Tier PI — Authentication / Identity
- [x] PI001  user keys on the Server: format, labels ➕ 2026-10-13 ✅ 2026-11-28
- [x] PI002  access rights within an Account ➕ 2026-10-13 ✅ 2026-11-28
- [x] PI003  Server key rotation ➕ 2026-10-13 ✅ 2026-11-28
- [x] PI004  hardware keys (FIDO2) ➕ 2026-10-13 ✅ 2026-11-29
- [x] PI005  post-quantum identity keys ➕ 2026-10-13 ✅ 2026-11-29
- [x] PI006  certificates and CA ➕ 2026-10-13 ✅ 2026-11-29
- [x] PI008  specify ML-DSA-65 and ML-DSA-87 Server identities, pin migration and rotation ➕ 2026-12-12 ✅ 2026-12-12
- [x] PI009  specify ML-DSA user authentication, authorization and credential migration ➕ 2026-12-12 ✅ 2026-12-12
- [ ] PI010  evaluate alternative signature families for Server and user authentication ➕ 2026-12-12
- [ ] PI011  evaluate FAEST signature sizes and authentication latency ➕ 2026-12-12
- [ ] PI012  evaluate MAYO public key sizes, security margins and credential encoding ➕ 2026-12-12
- [ ] PI013  evaluate SQIsign signing latency and verification cost under load ➕ 2026-12-12
- [ ] PI014  assess FN-DSA (Falcon) signature encoding, side-channel resistance and TLS support ➕ 2026-12-12
- [ ] PI015  evaluate dual signatures for the enhanced profile requiring both ML-DSA-87 and SLH-DSA to verify (PI007) ➕ 2026-12-13

# 10	Tier PJ — Security Considerations
- [x] PJ001  threat model ➕ 2026-10-13 ✅ 2026-11-29 ([draft and RJ001 review criteria](../specs/PROTOCOL.md#threat-model-pj001-draft))
- [x] PJ002  [consolidated security considerations](../specs/PROTOCOL.md#existing-protocol-safeguards-and-residual-risks) ➕ 2026-10-13 ✅ 2026-12-08
- [x] PJ003  Client protection against hostile escape sequences ➕ 2026-10-13 ✅ 2026-12-08
  - [Client rendering profile and RJ003 acceptance checks](../specs/PROTOCOL.md#client-terminal-protection-pj003-draft), including parser recovery, terminal restoration and attach-time modes.
- [x] PJ004  [denial of service analysis](../specs/PROTOCOL.md#denial-of-service-pj004-draft) ➕ 2026-10-13 ✅ 2026-12-12
- [x] PJ005  metadata leaks: [keystroke timing](../specs/PROTOCOL.md#keystroke-timing-pj005-draft) ➕ 2026-10-13 ✅ 2026-12-12

# 11	Tier PK — Interoperability / Test Vectors
- [ ] PK001  complete CDDL schema ➕ 2026-10-13
- [x] PK002  test vectors ➕ 2026-10-13 ✅ 2026-12-13
- [x] PK003  conformance scenarios ➕ 2026-10-13 ✅ 2026-12-13
- [x] PK004  [criteria for version 1.0, first final wire version](RELEASE_CRITERIA.md) ➕ 2026-10-13 ✅ 2026-12-13
- [ ] PK005  IANA registration: ALPN, port ➕ 2026-10-13
- [x] PK006  evaluate [Open Quantum Safe liboqs](https://openquantumsafe.org/liboqs/) for KEM and signature prototypes, test vectors and cross-implementation checks (PB014, PI010) ➕ 2026-12-12 ✅ 2026-12-13

# 12	Backlog — on request
Items taken up only when users ask for them.
- [ ] PG005  UDP forwarding ➕ 2026-10-13
- [ ] PI007  evaluate SLH-DSA for Server Identity signatures and specify an optional TLS profile ➕ 2026-11-29
- [ ] PB010  evaluate HQC-KEM for hybrid TLS key exchange and specify group negotiation and downgrade policy ➕ 2026-11-29
