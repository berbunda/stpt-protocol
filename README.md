# stpt-protocol

[Documentation](https://berbunda.github.io/stpt-protocol/) · [English overview](website/index.md) · [Обзор на русском](website/ru.md) · [Build locally](website/README.md)

Secure Terminal Processing Tools (STPT) provides authenticated remote terminal access over QUIC. A Client can reconnect to a retained Session after losing its Connection. Start with the [draft-118 overview and example exchange](specs_en/PROTOCOL.md#protocol-overview).

На русском языке · [Спецификация](specs_ru/PROTOCOL-RU.md) · [Схема CDDL](specs_ru/stpt-ru.cddl) · [Решения](specs_ru/DECISIONS-RU.md) · [Дорожная карта](docs_ru/ROADMAP-RU.md)

[Protocol specification](specs_en/PROTOCOL.md) · [CDDL schema](specs_en/stpt.cddl) · [Validation guide](specs_en/SCHEMA.md) · [Schema review](docs_en/PL003_REVIEW.md) · [Roadmap](docs_en/ROADMAP.md)

**[PL008 decision of 2026-12-14](docs_en/PL008_DECISION.md) — publication on hold.** The transport identifiers and evidence for optional features remain open. The [RL007 Client fix](https://github.com/berbunda/stpt/blob/main/docs_en/TESTS.md#rl007-request-result-scope) awaits reassessment under W4 and W6. Wire version 1 is restricted to isolated tests.

The [STPT 1.0 candidate scope](specs_en/PROTOCOL.md#scope-for-stpt-10-pl001) covers both transport profiles and six optional capabilities. The [release criteria](docs_en/RELEASE_CRITERIA.md) distinguish final wire publication from program release. The [PL002 review](specs_en/PROTOCOL.md#section-review-for-stpt-10-pl002) requires a full TLS handshake on reconnect and preserves Session reattach. The current wire version remains draft `0xFF000001`.

[Pinned draft-117 for IANA](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md) · [PL011 verification](docs_en/PL011_REVIEW.md) · [Проверка ссылок](docs_ru/PL011_REVIEW-RU.md)

[PK008](docs_en/PK005_IANA.md) tracks ALPN `stpt` only. No service name or port is requested. STPT has no default UDP port. Configure both endpoints explicitly, including after registration. Earlier software inferred UDP 843. Follow the [deployment and trust procedures](docs_en/PL004_REVIEW.md) before changing a destination.

[Conformance scenarios](specs_en/CONFORMANCE.md) cover Client and Server behavior, observable outcomes and reporting for the core protocol and all six capabilities.

The [version 1 candidate scenarios](specs_en/CONFORMANCE-1-candidate.md) use [separate fixtures](specs_en/vectors-1-candidate.json). The [PL005 review](docs_en/PL005_REVIEW.md) records negotiation in both roles under isolated test policies.

The [PL006 index](docs_en/PL006_INDEX.md) connects mandatory clauses to scenarios and source inspections. The [W5 review](docs_en/PL006_REVIEW.md) reports independent peer exchanges and checks for all six capabilities.

The [PL007 security review](docs_en/PL007_REVIEW.md) covers both profiles, handshake sizes, admission, independent primitive checks and residual risks.

[Protocol test vectors](specs_en/VECTORS.md) include [machine-readable frames](specs_en/vectors.json) for all 40 assigned message types, authentication inputs and rejection cases.

The [draft threat model](specs_en/PROTOCOL.md#threat-model-pj001-draft) identifies the Client, Server and Account-process trust boundaries and the review criteria for Server privilege separation (RJ001). The [denial of service analysis](specs_en/PROTOCOL.md#denial-of-service-pj004-draft) covers admission, resource limits and recovery at both Endpoints.

The [keystroke timing draft](specs_en/PROTOCOL.md#keystroke-timing-pj005-draft) specifies optional cover traffic for interactive PTYs and defines the measurement criteria for RJ005. STPT 0.7.29-0 implements it with `connect --terminal-cover`.

PE001–PE005 define draft file transfer profile 1; the program implements the Channel envelope and ordinary POSIX file operations/transfers, explicit verified resume, Windows drive encoding/Client parsing and informational metadata (RE001–RE004 on available platforms). Windows terminal Server is implemented with ConPTY for its current Account/token (RC008); native Windows local-volume file service now uses that Account/token and resolves G3 (program 0.4.1-0); the [Tier RE scenario review](docs_en/RE_REVIEW.md) is complete in program 0.4.1-2, with fixes and real transfers above 4 GiB on both platforms. Implementation limits are recorded in specs_en/DECISIONS.md §20–§26. The [Tier PE scenario review](docs_en/PE_REVIEW.md) records the earlier specification checks.

[Protocol §17](specs_en/PROTOCOL.md) defines Client file permissions (PF001), routing to one Attachment (PF002), the Server-opened Channel for one locally approved read or create operation (PF003), and explicitly approved read-only directory mounts tied to that Attachment (PF004). These services are specified in draft form.

The [Tier PF scenario review](docs_en/PF_REVIEW.md) records the draft-54 routing, cancellation and mount-revocation scenarios for RF implementation.

The [combined RF review](docs_en/PF_REVIEW.md#combined-rf-implementation-review-045-1) records the 0.4.5-1 implementation checks and the fix for revoking a mount during a blocked read.

Program 0.4.2-0 implements the Client permission state for PF001. At that milestone, the Session-local request path and confirmation interface were still pending.

Program 0.4.3-0 implements the Session-local command and Attachment selection for PF002. Program 0.4.4-0 implements the PF003 Server-opened Channel for read and create, with one-time approval in a separate local terminal. Program 0.4.5-0 adds read-only Client directory mounts on Linux, with local revocation and automatic teardown when the bound Attachment, Session or Connection ends.

[Protocol §18](specs_en/PROTOCOL.md) defines draft TCP local, remote and dynamic (restricted SOCKS5 CONNECT) forwarding, Connection-scoped lifetime and Server/Client policy (PG001–PG004, draft-59). The [Tier PG scenario review](docs_en/PG_REVIEW.md) records acceptance criteria. Program 0.5.0-0 implements RG001–RG004 (recorded in draft-60): the foreground `forward` command, opt-in per-Account policy and native Account-authorized sockets. The CLI runs one rule per Connection. UDP forwarding stays in the on-request backlog.

Program 0.5.0-1 completed the [full 41-scenario RG review](docs_en/RG_REVIEW.md), with cancellation/quota/deadline fixes, foreground migration monitoring and Windows/Linux validation. Specification draft-61 records the result without changing the forwarding wire profile.

Draft-64 defines Server audit, terminal recording and Session command history. The [Tier PH scenario review](docs_en/PH_REVIEW.md) gives acceptance criteria for RH001–RH003.

Draft-93 defines baseline and enhanced hybrid transport profiles (§6.7). A Server silently drops attempts without a matching hybrid share.

Draft-73 defines organizational Server CA trust and short-lived user certificates (§9.6, §12.8). Program 0.7.6-0 implements both profiles (RI007), recorded in draft-75. Program 0.7.7-0 adds live user CA policy reload and offline certificate checks (draft-76).

Draft-95 requires ML-DSA user credentials and explicit migration of grants (§12, RI010).

Draft-94 requires ML-DSA-65 for baseline Server authentication and ML-DSA-87 for enhanced, with profile-bound rotation and explicit pin migration (§§9.4–9.6, RI009).

Draft-95 retires the Ed25519 FIDO2 method from draft-71 (§12.7).

Draft-70 defines planned Server key rotation with a signed transition and live TLS verification (§9.4).

Draft-69 adds per-key operation rights for keys sharing one Account (§12.6).

Draft-68 specifies administrator-managed authorized key files and labels (§12.5).

Draft-67 records RH003 Session command history in program 0.6.2-1, following the metadata journal and terminal recorder. Linux and Windows support opt-in shell reports and authenticated owner reads. Integrations must suppress private, echo-off and uncertain lines. Visible arguments in eligible commands can contain secrets.
