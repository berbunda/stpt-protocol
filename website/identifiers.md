# Identifier guide

[По-русски](identifiers-ru.md) · [Release criteria](#release) · [Gates](#gates) · [Scenarios](#tests) · [Requirements](#requirements) · [Protocol](#protocol) · [Program](#program)

Select a code to open its entry. Keep leading zeros when searching. For example, [W3](docs_en/RELEASE_CRITERIA.md#W3) covers IANA identifiers for release, while [W03](specs_en/CONFORMANCE.md#W03) tests stream closure and Channel rejection.

## Release criteria {{ #release }}

**W** (wire) covers publication of a protocol version. **A** (application) covers release of the program. Each decision requires all applicable checks. The table lists criteria. See [PL008](docs_en/PL008_DECISION.md) for the first wire assessment.

{release}

## Gates {{ #gates }}

**G** (gate) identifies a restriction on feature availability. The [registry](docs_en/GATES.md) retains resolved and retired entries.

{gates}

## Conformance scenarios {{ #tests }}

Scenario codes use one letter and two digits. In the [scenario tables](specs_en/CONFORMANCE.md), **C** tests the Client, **S** the Server and **B** both roles separately. The [version 1 candidate](specs_en/CONFORMANCE-1-candidate.md) uses the same codes.

{tests}

## Mandatory requirements {{ #requirements }}

In the [PL006 index](docs_en/PL006_INDEX.md), **L** identifies a line in the English specification. The number after the dot counts requirements on that line from one. **M** stands for MUST and **N** for MUST NOT. Check the revision before comparing line numbers.

For example, [L196.1](docs_en/PL006_INDEX.md#L196) forbids inferring a missing port. [L197.1](docs_en/PL006_INDEX.md#L197) requires explicit configuration support. Check both endpoints with [T09](specs_en/CONFORMANCE.md#T09) and [T10](specs_en/CONFORMANCE.md#T10).

## Protocol roadmap {{ #protocol }}

In **PK007**, **P** means protocol, **K** identifies the tier and **007** is the item number. Follow each link to the original wording and status on the [roadmap](docs_en/ROADMAP.md). ✅ marks completion, ❌ cancellation and ➕ a later addition.

{protocol}

## Program roadmap {{ #program }}

**R** (realisation) identifies the STPT implementation. The second letter identifies the tier and three digits identify the item. Links point to the published English program roadmap at revision `110deec`.

{program}

**RL** covers release preparation. This tier is absent from that revision.

Related release checks

- RL001 → [Criterion A1](docs_en/RELEASE_CRITERIA.md#A1)
- RL002 → [Criterion A2](docs_en/RELEASE_CRITERIA.md#A2)
- RL003 → [Criterion A3](docs_en/RELEASE_CRITERIA.md#A3)
- RL004 → [Criterion A4](docs_en/RELEASE_CRITERIA.md#A4)
- RL005 → [Criterion A5](docs_en/RELEASE_CRITERIA.md#A5)
- RL007 → [Error scope](docs_en/PL008_DECISION.md#finding-1--wrong-error-scope)
