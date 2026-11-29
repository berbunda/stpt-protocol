# STPT Gates

Restrictions affecting feature availability (RULES.md §1.4.3). Identifiers are permanent and MUST NOT be reused.

- G1  Server-side ECH: `rustls` supports ECH on the client only; server-side support is on the rustls roadmap (rustls/rustls#1980). ➕ 2026-10-10
- G2  Resolved ✅ 2026-11-22 (RC008, program 0.4.0-0). Historical restriction — Server mode on Windows: the Server needs a Unix PTY; on Windows `stpt server` is refused until ConPTY support (RC008). ➕ 2026-10-14 Windows terminal Server now uses ConPTY and the current process Account/token. Windows filesystem service is recorded separately under G3.

- G3  Resolved ✅ 2026-11-22 (program 0.4.1-0). Historical restriction — Windows Server file service lacked native Account/volume/reparse/private-staging support and selected no file capability. ➕ 2026-11-22 Native local-volume file operations, verified transfers/resume and metadata now use the current Account/token, pinned directory handles and private atomic publication. Existing-target upload replacement remains unsupported on both primary platforms; the complete Tier RE scenario review passed with fixes in 0.4.1-2 (see [RE_REVIEW.md](RE_REVIEW.md)).

- G4  Linux directory mounts (RF004, 0.4.5-0). The Server requires root, a usable FUSE device, fusectl and private mount namespace privileges. Setup also requires a kernel abort handle for the particular mount. The Linux Client requires a paired local consent terminal, procfs and confined openat2 lookup. Other platforms and Servers without the backend retain the individual file operations. ➕ 2026-11-24

- G5  Terminal input recording (RH002). Linux PTYs and Windows ConPTY do not supply atomic evidence of echo state for each accepted write prefix. Input capture is suppressed on both backends. Independently authorized Session output remains eligible under PH002. ➕ 2026-11-28

- G6  FIDO2 Client authentication requires libfido2 tools, an accessible non-discoverable CTAP2 Ed25519 credential and user presence. The Server uses its existing signature provider and requires no local token. ➕ 2026-11-29

- G7  Organizational certificate authentication requires explicit CA trust and current local direct-issuer CRLs for the complete path. User certificate login also requires a unique issuer, Account and URI grant. ➕ 2026-11-29
