# PL009 — capability evidence for W5

**PASS for PL009 · 2026-12-20.** Both roles, Baseline, loopback QUIC, explicit port, pinned Server and method 4. This addresses [finding 2](PL008_DECISION.md#finding-2--feature-evidence) under [T08](../specs_en/CONFORMANCE.md) and the [candidate scenarios](../specs_en/CONFORMANCE-1-candidate.md). PL008 remains on hold. RL002 owns both profiles across all four OS pairs.

## Inputs and scope

Draft-114, program 0.7.33-19 at `18a2a7496213184636cc5b8a183988af92899741` plus the 0.7.33-20 test changes. All 300 files under src, tests and vendor plus build.rs and the Cargo manifests matched the combined input after CRLF normalization. Windows 11 used the task-local version 1 override for the focused peers. Debian 12 ran the same checks and CLI pairs in a disposable offline build with only version 1 enabled. The native history test used that Linux binary on Debian 13 with Python 3. Native FUSE evidence is carried forward below. The deployed draft stays unchanged.

The Windows filter passed 20 tests. Debian passed 70 unit tests, the separate native history check and four CLI tests, including covered reattachment after idle expiry (71.76 s). Counts exclude ignored tests. The SHA-256 of the LF-normalized draft-114 PROTOCOL.md was `436c47c13b9386afc0781ce58ab49bdad70addc7f07ae539fee5972ec88e0b95`.

## Expected and observed effects

Each verdict includes both roles and the inactive tests below. Parameters refer to the focused HELLO exchange. The CLI forwarding pair additionally permits modes 1–3 with 8 rules and 64 flows.

| ID and selection | Expected | Client observation | Server observation | Verdict |
|---|---|---|---|---|
| 1 · profile 1, one Channel | Gate file operations and enforce limits | Push, stat, list and pull preserved 150000 bytes. Without selection the API refused to open. | With a separate limit of two, the third open failed with 6. Control remained usable and capacity returned after FIN. | PASS |
| 2 · profile 1, one Channel | Require local consent before access | Approved read and create transferred the expected bytes. A collision preserved the file. Refusal disclosed no file. | The Session caller received the data or denial. Explicit refusal ended with ACCESS_DENIED and FIN. | PASS |
| 3 · integer 1 with 2 | Require 2, selection and approval for a read-only mount | Selection of 3 alone closed with 1. With only 2 selected, action 3 reset the Channel with 7, no contact with the consent listener, and control still worked. | Offer of 3 alone ignored. Without FUSE only 2 selected. Native approval exposed the subtree in the target Session, denial created no mount and revocation stopped open-handle access. | PASS |
| 4 · profile 1, one rule, one flow, mode 3 | Limit forwarding to negotiated, authorized flows | Local and remote TCP pairs exchanged binary data and propagated half-close. No forwarding state after refusal. | Disabled policy omitted 4. An unauthorized flow had no target side effect. A rule without 4 closed the Connection. | PASS |
| 5 · integer 1 | Gate reads, validate whole pages and continue by cursor | The actual history command requested cursors 0 and 64, consumed 64 + 1 entries and stopped. Duplicate IDs and empty continuation pages failed validation. | Native capture returned the submitted line, then an empty page past it. Without selection a valid history request closed with 1. | PASS |
| 6 · true | Require separate opt-in per Attachment | Declined cover stopped before authentication or Channel open. Covered input split at 254 bytes, padding did not advance replay offsets. | Covered PTY exchanged idle and data cells. A plain PTY after selection sent ordinary data and closed on a valid cell. A rejected takeover left the old pipe usable. | PASS |

## Inactive messages

Each receiver passed 49 fresh authenticated Connections. For each of the 24 types (0x4000–07, 0x4010–1A, 0x4020–22, 0x4030, 0x4040), omit the capability, then offer it without selection. Test unassigned 0x4FFF separately. The controlled Server declined valid offers. The controlled Client used unsupported parameters for 1, 2, 5 and 6, omitted dependency 2 for 3 and encountered disabled policy for 4. Unknown HELLO key 99 and unknown capability 99 did not interrupt the exchange.

The Server answered SESSION_LIST before injection. The Client sent SESSION_LIST and received the injected type instead of its result. Both closed with PROTOCOL_VIOLATION (1) in every case. These control-stream probes check type and state rejection together. They use empty maps except for the valid Server-bound history request. Separate Channel tests cover files, forwarding, PTY cells and mount action 3, including both omission and refusal of 3 while 2 stays active. The action is a core CHANNEL_OPEN and its rejection leaves the Connection alive.

## Carry-forward and reproduction

Debian 13 A3 on `a5ed4ae30e3ea763426261525f21566648c02a1f` (0.7.33-18, draft wire) passed all eleven native FUSE lifecycle cases and two-mount service loss. From -18 to -19 the only src changes read two Windows PowerShell launchers from build output. Linux HELLO, authorization, consent, reverse access, FUSE, Session handling and tests/terminal.rs were unchanged. The -20 changes touch tests and version metadata only. Version selection precedes the same capability checks. Neither the mount gate nor the data path branches on the selected wire number. This comparison carries forward the native effects only. Windows and the container lack native Server mount support.

See [program checks](https://github.com/berbunda/stpt/blob/main/docs_en/TESTS.md#pl009) and [A3](https://github.com/berbunda/stpt/blob/main/docs_en/RL003_REVIEW.md). The initial Linux history fixture lacked Python and returned no line. The Windows sandbox could not authenticate the test Account. Repeat with Python and normal Windows ACLs respectively. Only the successful repeats count.
