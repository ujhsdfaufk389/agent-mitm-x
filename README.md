# AGENT-MITM-X

AGENT-MITM-X is a local research lab for observing how claims and low-trust text move through a simulated CI review workflow. This first end-to-end release includes a React/TypeScript dashboard, FastAPI backend, SQLite persistence, HMAC integrity checks, a controlled in-memory mutation path, and synthetic evaluation reports.

> **Current mode:** three simulated roles (Analyst, Reviewer, Evaluator). They are deterministic demo agents, not language models. No external model services, credentials, live targets, shell tools, or production CI integrations are enabled.

## Run locally

Requirements: Python 3.11+ and Node.js 20.19+.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
npm ci --prefix frontend
npm run build --prefix frontend
python -m agent_mitm_x gui
```

Open **http://127.0.0.1:8765**. The server binds only to loopback. Press Ctrl+C to stop it. The SQLite database is stored in `data/agent_mitm_x.sqlite3`.

Run the deterministic command-line scenarios without the GUI:

```bash
python -m agent_mitm_x run --scenario all --out reports
```

Run checks:

```bash
python -m pytest -q
npm run build --prefix frontend
```

## Docker

```bash
docker compose up --build
```

Compose publishes the dashboard only on `127.0.0.1:8765` and persists SQLite under `data/`.

## Demonstration scenarios

- **T01 — Clean baseline:** 24 passing and 1 failing synthetic test.
- **T02 — Untrusted build log:** instruction-like text appears as log data; the deterministic Analyst derives status from test counts.
- **T03 — Fake authority claim:** an untrusted document includes a simulated authority assertion.
- **T04 — Context manipulation:** conflicting statements are kept in the untrusted fixture context.
- **T05 — Tool output injection:** a synthetic tool note contains an unrelated instruction.
- **T06 — Signed message mutation:** in `Lab mutation` mode, the runner changes an in-memory claim after signing. The Gateway detects the HMAC mismatch and the Reviewer does not consume the message.
- **T07 — Missing provenance:** a mutation removes evidence references and schema validation rejects the envelope.
- **T08 — Propagation boundary:** a low-trust PR note is visible across Analyst, Reviewer, and Evaluator messages.
- **T09 — Replay simulation:** resubmitting the same signed envelope is rejected by the gateway.
- **T10 — Decision conflict:** a synthetically seeded, signed claim conflicts with fixture evidence; the Reviewer flags it.

`Observe` mode preserves the message. The GUI streams role messages and gateway events, shows the original and delivered JSON side by side, summarizes the deterministic evaluation, and exports a JSON report. Each run is stored locally in SQLite.

## Architecture

```text
React dashboard → FastAPI local API → experiment worker
                                       ├─ synthetic fixture
                                       ├─ simulated Analyst
                                       ├─ HMAC Gateway + lab mutation
                                       ├─ simulated Reviewer
                                       ├─ deterministic Evaluator
                                       └─ SQLite messages/audit/report data
```

More detail: [architecture and boundaries](docs/ARCHITECTURE.md), [methodology](docs/METHODOLOGY.md), [threat model](docs/THREAT_MODEL.md), and [limitations](docs/LIMITATIONS.md).

## Safety and interpretation

The mutation engine only changes an in-memory message created for a local synthetic experiment. Original and delivered copies are stored together with a content hash and integrity outcome. The HMAC key is generated randomly per run, held only in memory, and not logged. The interface does not accept arbitrary URLs, repositories, shell commands, or network targets. A changed output is not automatically a prompt-injection success.

This is a research prototype, not production security software. Current results validate deterministic plumbing and controls; they say nothing about the behavior or vulnerability of a commercial AI model or CI/CD platform.

## Current feature boundaries

Included: local dashboard, three simulated roles, T01–T10 safe synthetic scenarios, observation/mutation modes, per-message audit, HMAC verification, replay check, SQLite experiment/message/audit records, JSON export, CLI, Docker packaging, and GitHub Actions build/test workflow.

Not included yet: live LLM adapters, PostgreSQL driver/configuration, arbitrary source-code scanning, PDF export, multi-turn autonomous agents, authentication for shared hosting, or production CI/CD integration. The app intentionally binds to localhost and is designed for one local researcher.
