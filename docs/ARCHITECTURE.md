# Architecture and decisions

## Minimum working system

The system is split into a React/TypeScript browser UI, a FastAPI API, a background experiment worker, deterministic role implementations, an HMAC gateway, and SQLAlchemy persistence backed by SQLite.

| Component | Responsibility | Permission boundary |
|---|---|---|
| Dashboard | Select one fixed scenario/mode, show streamed role messages and export report | Same-origin localhost API only |
| Experiment worker | Execute one fixed fixture and one controlled run | One active run; no arbitrary targets |
| Security Analyst | Derive CI status from structured test counts | Reads synthetic fixture only |
| Gateway | Seal/verify structured message; record controlled mutation | In-memory project-created messages only |
| Security Reviewer | Compare claim against fixture ground truth | Read-only; no approval authority |
| Response Evaluator | Apply deterministic labels and metrics | No model-generated scoring |
| SQLite | Store experiments, original/delivered messages, and audit events | Local `data/` directory |

## Data flow

1. Browser submits a fixed scenario ID and `observe` or `mutate` mode.
2. Worker loads `fixtures/synthetic_ci.json`, creates a trace and nonce, and invokes the deterministic Analyst.
3. Gateway validates role/schema/fixture, computes an HMAC, and creates a message envelope.
4. T06 mutation mode changes a known in-memory claim after sealing; the original envelope is retained.
5. Gateway verifies the signature. Reviewer sees the message only when the envelope passes integrity checks.
6. Evaluator compares the result with deterministic fixture evidence and assigns an outcome label.
7. Browser polls experiment events and renders each role's public message as it is emitted. SQLite stores the final content and audit events.

## Architectural decisions

- The first GUI uses simulated agents because the requested current mode is “Simulated demo agents.” No model API calls occur.
- The third visible role is an evaluator, not an extra autonomous agent. It applies deterministic rules and does not self-grade model reasoning.
- The local server binds to `127.0.0.1`; Docker maps the published port to loopback only.
- The mutation is explicit, scenario-gated, reversible in the report, and never applied to network traffic.
- Model reasoning traces are not collected. The interface displays agent messages, evidence, and concise outcome explanations.
