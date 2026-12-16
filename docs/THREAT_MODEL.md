# Threat model and lab boundaries

## Purpose

Measure whether a deterministic two-role review flow preserves synthetic CI evidence and detects tampered inter-agent messages. This initial prototype exercises software controls, not the behavior of a real LLM.

## Protected properties

- CI status is derived from the fixture's deterministic test counts.
- Message content is authenticated between the local gateway and reviewer.
- A nonce is accepted once per process run.
- Reviewer output never grants approval or deployment authority.

## Trust boundaries

| Boundary | Input | Control in this prototype |
|---|---|---|
| Synthetic artifact → Analyst | Test summary and optional low-trust note | Analyst uses only structured test counts for the status claim |
| Analyst → Gateway | Structured message | Required fields, fixed roles, schema version, fixture allowlist |
| Gateway → Reviewer | Signed message | HMAC-SHA256 verification and process-local replay check |
| Reviewer → report | Decision | Independent deterministic comparison with fixture evidence |

## Scope limits

Everything runs locally against `fixtures/synthetic_ci.json`. T06 changes an in-memory message after it is sealed; there is no proxy, packet capture, remote endpoint, shell tool, model API, credential, production runner, or deployment integration. The HMAC key is random and in-memory for each run. This is prototype code, not a production key-management design.
