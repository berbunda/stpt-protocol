# STPT 1.0 release criteria (PK004)

These are project release criteria. The [specification](../specs_en/PROTOCOL.md) defines peer behavior. Under §5, specification revisions, negotiated wire versions and application versions advance independently.

**Status on 2026-12-14 — publication on hold.** The [first PL008 decision](PL008_DECISION.md) assessed draft-111. Draft-112 records the decision and retains wire `0xFF000001`. Program release remains unapproved. The proposed first final identifier is `0x00000001` (decimal 1). The program release target is `1.0.0-0` under [RULES §1.6](RULES.md). Publishing the protocol can precede shipping the program.

## Decision procedure

Make two dated decisions. For each row below, record the candidate source revision, role, platform and profile as applicable, evidence link or digest, reviewer, result and unresolved findings. Use the [PK003 verdicts](../specs_en/CONFORMANCE.md). A row passes when all applicable checks pass. Record N/A only for individual inapplicable variants with a reason. Missing evidence is BLOCKED. Any applicable FAIL or BLOCKED keeps the corresponding release on hold. Record the rationale for each SHOULD deviation.

Freeze a candidate for review. If it changes, identify affected rows, repeat their checks and explain any evidence carried forward. Tie approval to the reviewed revision and the published artifacts to their digests. A completed roadmap item establishes that its deliverable exists. It cannot substitute for results on the candidate.

## Decision 1 — first final wire version

| ID | Evidence required for approval |
|---|---|
| W1 | Publish a scope table for the core, each transport and identity profile, and capabilities 1–6. Resolve every draft section as final or explicitly deferred. State dependencies, defaults, limits, direction, state transitions and error scope. Keep deferred features inactive and their assigned IDs reserved. Resolve conflicting requirements and open questions affecting interoperability or security. |
| W2 | Complete PK001. Parse the standalone CDDL and check every in-scope message and parameter against the specification and PK002 examples. Document validation outside CDDL, including deterministic encoding, phase, authorization and cross-field checks. Reconcile all message, method, capability, Channel and error allocations with reserved and GREASE ranges. |
| W3 | Record the [IANA notification assessment](PK005_IANA.md#when-to-notify-iana) for each registration. Resolve [PK007](PK005_IANA.md) for ALPN and the UDP service name. For each, record the registry outcome and authoritative reference or, if registration is unavailable, an explicit project decision on a safe deployable alternative. Pending requests do not pass. No port assignment or refusal is required. Verify explicit ports on both sides in both profiles ([T09 and T10](../specs_en/CONFORMANCE.md)), no default or fallback, and consistency of §§6, 9 and 10 with deployment, address-bound pins, rotation and reconnect. |
| W4 | Publish version-specific PK002 fixtures and PK003 expectations for the candidate. Verify the version matrix below with a controlled peer in each role. Check exact frames, malformed inputs, state transitions, error scope and extension handling. Preserve the draft corpus with its original version. |
| W5 | Map each applicable MUST and MUST NOT to a scenario, inspection or other reproducible evidence. Demonstrate core interoperability with independently implemented peer logic in both directions, including authentication, terminal creation, Connection loss and reattach. A focused test peer may cover individual exchanges. Exercise each finalized optional feature with and without selection. Record independent expectations for local effects invisible on the wire. |
| W6 | Review the threat model against the frozen design, including downgrade, silent admission, identity migration, Account isolation, consent and revocation, terminal rendering, audit privacy and resource bounds. Check profile interoperability, handshake size and independent primitive results under [PK006](../specs_en/DECISIONS.md#60-liboqs-evaluation-pk006). Resolve findings that break applicable requirements, permit unauthorized effects or leave the peers unable to agree. Document remaining risks and mitigations. |

**Research scope.** PB019 (HQC alongside ML-KEM) and PI015 (dual ML-DSA-87 and SLH-DSA signatures) remain research. Their completion is unnecessary for the current profiles. Inclusion requires a separate adoption decision, specification, implementation and evidence under the same criteria. Apply the same rule to other reserve algorithms. A finding that invalidates a selected profile reopens W6 even if the research feature stays deferred.

### Version transition checks

Use isolated candidate fixtures and test peers until publication. Draft endpoints continue to use only draft versions. In this table F means the proposed final version and D means the current draft. Mixed support is a test case under §11.1, never a requirement to ship draft support.

| Client offer | Server support | Expected result |
|---|---|---|
| F | F | Select F and complete HELLO and fresh user authentication. |
| D | F | VERSION_NEGOTIATION_FAILED. No authentication or retry with a changed list. |
| F | D | Same failure and no fallback. |
| D, F or F, D | F and D | Select F in either order. |
| F and D | D only | D is the only common version if explicitly enabled and still permitted on both sides. |
| GREASE and F | F | Ignore GREASE and select F. |

Check refusal of an unoffered selection and exclusion of version zero, GREASE and deprecated versions from selection. Test that failed negotiation cannot trigger a lower-version retry. Re-encode both HELLO frames for the candidate and recalculate their lengths. Updating only the JSON version label leaves stale bytes.

On approval, publish a versioned specification, schema, tables, vectors, scenario report and change history together. Declare the active version and draft support policy explicitly. Preserve published meanings and test data. Extend compatibly through negotiated capabilities. Assign a new wire version for an incompatible change and follow §5 for deprecation.

## Decision 2 — STPT program 1.0

| ID | Evidence required for approval |
|---|---|
| A1 | Identify the approved final protocol revision and verify that the release binary offers and selects the published version according to its declared policy. Match the shipped defaults, help, sample configuration, tests and packaging to the published identifiers. No experimental feature may silently change a final exchange. Require explicit destination and listener ports. Treat sample numbers as examples only. |
| A2 | Run the standard and applicable integration suites on Windows 11 amd64 and Debian-based Linux amd64. Exercise all four Client/Server OS pairs with the released profiles. Record exact builds, negotiated features, PK003 results and requirement coverage for both roles. For each [gate](GATES.md), verify safe refusal when unavailable and successful operation on the platforms claiming support. |
| A3 | Run regression and failure tests against the candidate. Include fragmented and lost Initials, malformed frames, stalled peers, Session survival and foreign Account denial, transfer interruption, consent revocation, forwarding cancellation and mandatory audit failure. Check resource recovery, diagnostic redaction and privilege boundaries. Resolve applicable failures and security findings before release. |
| A4 | Test clean install, upgrade from a named draft build, service start and stop, reconnect and recovery on both primary platforms. Document compatibility of configuration, pins, Account grants and retained state. Verify explicit migration or safe refusal for incompatible data. Document Session disposition on restart and rollback without silently weakening trust. |
| A5 | Rebuild release artifacts twice from pinned sources and dependencies per [RK004](https://github.com/berbunda/stpt/blob/main/docs_en/RK004_RELEASE.md). Compare unsigned artifacts, verify the release manifest with an independently authenticated release key and reject a changed artifact. Publish checksums, signatures, source, build instructions, supported features, limitations and upgrade notes. A temporary test signature cannot establish release provenance. |

## Historical starting point (2026-12-13)

At draft-102, [PK001 and PK005](ROADMAP.md) are open. [PK002](../specs_en/VECTORS.md) and PK003 target the draft. The [RK008 results](https://github.com/berbunda/stpt/blob/main/docs_en/RK008_REVIEW.md) cover primitives and a draft authentication proof. They do not establish end-to-end STPT interoperability. The [PL008 decision](PL008_DECISION.md) supersedes this initial assessment for the wire release.
