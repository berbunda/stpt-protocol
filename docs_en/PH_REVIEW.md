# Tier PH specification review

2026-11-27 · draft-64 · PH001–PH004

This walkthrough traces events from admission through capture, storage, readout and cleanup against [PROTOCOL.md](../specs_en/PROTOCOL.md). The expected outcomes below are acceptance criteria for RH001–RH003. PH004 applies to all three. No RH implementation or platform tests were run.

## Findings resolved in draft-64

| Gap in draft-63 | Resolution |
|---|---|
| Two simultaneous actions on one Connection could produce indistinguishable outcomes. UTC alone could repeat, and automatic expiry had no acting key. | Run and sequence order survive clock changes and rotation. Scoped operation references pair admission with outcome. Automatic cleanup has a Server cause (§19.1). |
| History reads and capture policy changes had no required audit event. The generic rejection logging guidance could expose invalid content at debug verbosity. | Record content access decisions and policy changes as metadata. Bound local reasons and exclude rejected payloads from diagnostics (§13.1, §19.1–19.2). |
| A volatile queue could satisfy “protected acceptance” immediately before a crash. Checking only a configured pathname could allow an unsafe rotated sink or spool. | Require persistent acknowledgement for mandatory admission and check the actual sink and access controls before use. Preserve cleanup when writing fails (§19.2–19.3). |
| Partial PTY writes, eligibility changes and queued capture across policy disable lacked an explicit ordering. | Check eligibility for each delivered prefix. Suppress unsupported input capture and discard pending work that lost authorization (§19.4). |
| A purported Session ID or inherited reporting handle could bind shell text to the wrong source. | Bind the reporting interface at the Server, constrain inheritance and reject stale producers. Bound work before buffering (§19.5). |
| Access could be revoked while a history page was queued. A malformed final entry could reach the display after a valid prefix. | Order page release with revocation and removal. Define error field shape and validate the entire page before display (§19.6). |

## RH001 — Event audit and protected storage

| Scenario | Expected observation | Protocol |
|---|---|---|
| Handshake times out before authentication. Another Connection claims an Account but fails authentication. | Record each locally observed outcome with an unauthenticated actor. Never promote the claimed Account or key to an authenticated identity. Authentication failures remain uniform on the wire. | §12.4, §19.1 |
| Key A creates a Session, loses its Connection, and key B of the same Account reattaches and requests termination. | One Session reference spans both Connections. A is the creator, B acts on termination. Losing A's Attachment does not imply process exit. | §15.2, §19.1 |
| QUIC migrates, then a detached Session expires with no user request. | Migration preserves the Connection reference. Expiry and any observed exit are Server-caused lifecycle events. | §15.8, §15.12, §19.1 |
| Two transfers overlap. One upload is admitted but publication fails. A later operation reuses a request ID. | Correlate admissions and outcomes separately. Only successful publication can be recorded as such. No paths, bytes or resume tokens enter events. | §16, §19.1–19.2 |
| A Client grants a file request but the result is lost. A forwarding flow is refused while its rule remains open. | Record the observed stage and unknown remote outcome for the file request. Record refusal on the flow, without inventing a rule closure or logging its destination. | §17–18, §19.1 |
| An authorized user reads history, another Account tries the same ID, and a recording policy changes. | Record category, decision and applicable actor metadata. Neither page text nor private refusal details reach logs or peer diagnostics. | §13.1, §19.1–19.2 |
| Clock moves backwards across rotation, then the Server restarts after admission with no completion. | Ordering within a run remains unambiguous. The next run is distinct. The incomplete operation has unknown outcome. | §19.1 |
| A sink is replaced during rotation or a same-identity Session can read a proposed spool. | Refuse the unsafe object before writing. Exercise equivalent protection on temporary copies, archives and export, including destination authentication in transit. | §19.2 |
| Repeated refusals from different actors fill the logger while its disk is full. | Bound queue, aggregation and diagnostic rate. Combine only identical refusals in the same context. Emit an independent protected degradation signal and record interval and count (or unknown count) on recovery. | §19.3 |
| Mandatory audit has only volatile queue space. Later a persistent spool accepts admission but the result writer fails. | First action is refused before dispatch. Second action may proceed after acknowledgement. Report subsequent loss without repeating the action. Detach, revoke, terminate and reap still run. | §19.3 |

## RH002 — Terminal recording

| Scenario | Expected observation | Protocol |
|---|---|---|
| New Account starts a Session; operator later enables disclosed output-only capture. | All content capture starts off. Record only new output after enable. Replay backlog, input and history stay outside this capture. | §15.11, §19.4 |
| A write accepts a prefix; echo changes before retry of the suffix. Another Attachment sends input. | Record each provably echo-on accepted prefix once with its origin and delivery order. Suppress uncertain or echo-off bytes without lengths, timing placeholders or a loss marker. | §15.9, §19.4 |
| Read-only Attachment sends input, piped stdin receives a secret, or the PTY backend can only sample echo before a write. | Apply the terminal protocol violation to the read-only sender. None of these inputs qualifies for recording. Eligible output can still be recorded. | §15.9, §19.4 |
| Two Attachments receive the same output; both detach, output continues, then one resumes after migration or reconnect. | Capture each source chunk once, including detached output. Replayed bytes and synthesized modes create no additional entries. | §15.11–15.12, §19.4 |
| A process emits a secret or terminal control sequence on stderr just before exit. | With output capture enabled, pipe stderr retains its stream label. A PTY retains its merged stream. Drain final output, protect it as sensitive and render control characters inert on review. | §14.7, §19.4 |
| Capture queue fills, then policy is disabled with authorized bytes still pending. | Terminal delivery continues. Mark actual recorder loss without payload. Discard work that lost authorization and do not import the gap when re-enabled. | §19.3–19.4 |

## RH003 — Collection and paged history reads

| Scenario | Expected observation | Protocol |
|---|---|---|
| A shell edits a multiline command and reports the submitted line. An application prints prompt marks, or no qualifying integration exists. | Store the eligible report as one entry. Output and raw keys create none. History can operate with both transcript directions disabled. | §19.4–19.5 |
| A line includes an echo-off fragment, the shell suppresses it, or eligibility is uncertain. | Omit the whole line. Visible arguments in otherwise eligible commands may still contain secrets and require content access controls. | §19.5 |
| A child presents another Session ID, a producer sends invalid UTF-8 or 4097 bytes, or a report arrives after Session removal. | Derive ownership from the reporting interface. Prevent unintended handle inheritance. Bound intake and reject invalid, oversized or late reports without a partial entry or payload diagnostic. | §13.1, §19.5 |
| Capability 5 is absent, offered with an unsupported value, selected incorrectly, or used before authentication. | Ignore unsupported offers. An invalid selection or out-of-state request is a Connection protocol violation. Valid selection alone starts no collection and grants no read access. | §8.4, §11.2–11.4, §19.6 |
| An owner reads an empty history without attaching. Other requests name a foreign, missing or read-denied Session. The authorized store then fails. | Empty success has keys 2 and 3 with an empty array and false. All three inaccessible cases return SESSION_NOT_FOUND. A storage failure returns INTERNAL_ERROR. Both error shapes omit keys 2 and 3. | §15.2, §19.6 |
| More than 64 entries are retained, or 4096-byte commands reach the peer message bound first. Entries expire and new ones arrive between pages. | Respect both limits including CBOR overhead. Page strictly after the cursor even if that entry expired. Return a nonempty advancing page while more entries remain and never recycle IDs. | §7.2, §19.5–19.6 |
| A page has been prepared when access is revoked or the Session removed. A backup is restored after restart. | A revocation or removal ordered before release discards the prepared page and yields SESSION_NOT_FOUND. Already released bytes cannot be recalled. A backup cannot revive protocol access. | §19.5–19.6 |
| A page has a valid prefix followed by a duplicate ID, oversized command, 65th entry or empty continuation; an error carries content fields. | Reject the malformed response before displaying any part. For valid text containing control characters, escape those characters and never execute the text. | §7.4, §19.6 |

RH validation still requires real sink permissions and rotation under the service and Session identities, PTY delivery-time evidence or verified suppression on each backend, and authenticated two-Account tests of the read and revocation paths. A compromised Server administrator can alter local records; a compromised shell can invent its own reported commands. Neither record type proves what a process executed.

RH001 implementation evidence (program 0.6.0-0) is in the [program review](https://github.com/berbunda/stpt/blob/main/docs_en/RH_REVIEW.md). It covers native sink protection, rotation and durable admission. The [RH002 review](https://github.com/berbunda/stpt/blob/main/docs_en/RH_REVIEW.md#rh002-terminal-recording) maps the six terminal scenarios to program 0.6.1-0 tests. The [RH003 review](https://github.com/berbunda/stpt/blob/main/docs_en/RH_REVIEW.md#rh003-session-command-history) maps the eight history scenarios to program 0.6.2-1 tests.
