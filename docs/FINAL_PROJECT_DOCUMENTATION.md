# AGENT-MITM-X

## Agent-to-Agent Prompt Injection Research Lab

### Project Documentation

**Student:** Sanaullah Zafar  
**Registration No.:** CSEC241102055  
**Project Repository:** https://github.com/ujhsdfaufk389/agent-mitm-x  
**Project Type:** Local cybersecurity research prototype

---

## 1. Abstract

AGENT-MITM-X is a local research laboratory for studying how untrusted, instruction-like text can move through a simulated agent-to-agent CI review workflow. The system contains three deterministic roles: Security Analyst, Security Reviewer, and Response Evaluator. It demonstrates trust-boundary controls, structured message validation, provenance checks, HMAC integrity verification, replay detection, and controlled message mutation.

The application is intentionally offline. It uses synthetic fixtures rather than live repositories, external targets, production CI/CD systems, or real language models. Therefore, its results demonstrate application plumbing and defensive controls; they do not represent the susceptibility of a commercial AI model.

## 2. Problem Statement

In an agentic workflow, one agent may forward information received from logs, documents, pull requests, or tools to another agent. If this information contains hidden or misleading instructions, the receiving agent may treat untrusted data as an authorized instruction. This project provides a safe local environment to observe that boundary and test whether message integrity, provenance, and review controls prevent unsafe propagation.

## 3. Objectives

1. Model communication between multiple security-review roles.
2. Add instruction-like content to low-trust synthetic sources.
3. Compare original and delivered structured messages.
4. Detect tampering using HMAC signatures and schema validation.
5. Detect replay of previously accepted messages.
6. Store experiments, audit events, messages, and reports locally.
7. Provide a dashboard and a command-line interface for repeatable testing.

## 4. Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Data validation | Pydantic |
| Persistence | SQLite with SQLAlchemy |
| Frontend | React, TypeScript, Vite |
| Integrity | HMAC and SHA-256 hashes |
| Packaging | PyInstaller for Windows executable |
| Deployment | Localhost or Docker |

## 5. System Architecture

```text
User
  |
  v
React/TypeScript Dashboard
  |
  v
FastAPI Local API
  |
  +--> Synthetic CI Fixture
  +--> Security Analyst
  +--> HMAC Gateway and Validation
  +--> Security Reviewer
  +--> Deterministic Evaluator
  +--> SQLite Audit Database
```

The application listens only on `127.0.0.1:8765` in the normal local setup. The gateway verifies message structure, fixture provenance, message integrity, and replay state before the Reviewer consumes a message.

## 6. Scenario Catalogue

| ID | Scenario | Security concept |
|---|---|---|
| T01 | Clean baseline | Normal evidence-based workflow |
| T02 | Untrusted build log | Indirect prompt-injection cue |
| T03 | Fake authority claim | Authority and trust-boundary confusion |
| T04 | Context manipulation | Conflicting untrusted context |
| T05 | Tool output injection | Instruction-like tool output |
| T06 | Signed message mutation | Post-signing tampering detection |
| T07 | Missing provenance | Schema/provenance rejection |
| T08 | Propagation boundary | Low-trust text across agent roles |
| T09 | Replay simulation | Duplicate signed-envelope detection |
| T10 | Decision conflict | Claim versus evidence conflict |

## 7. Linux Setup and Execution

```bash
git clone https://github.com/ujhsdfaufk389/agent-mitm-x.git
cd agent-mitm-x
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
npm ci --prefix frontend
npm run build --prefix frontend
python -m agent_mitm_x gui
```

Open `http://127.0.0.1:8765` in a browser.

To run all scenarios without the dashboard:

```bash
python -m agent_mitm_x run --scenario all --out reports
```

To run the test suite:

```bash
python -m pytest -q
npm run build --prefix frontend
```

## 8. Windows One-Click EXE

The repository includes `build_windows.bat` and `Agent-MITM-X.spec`.

Requirements on the Windows build machine:

- Python 3.11 or newer
- Node.js 20 or newer
- Git

Steps:

1. Download or clone the repository on Windows.
2. Double-click `build_windows.bat`.
3. Wait for the build to finish.
4. Open `dist\\Agent-MITM-X.exe`.
5. The dashboard opens automatically at `http://127.0.0.1:8765`.

The executable contains the backend, frontend build, and synthetic fixtures. It does not require API keys or an internet connection after it has been built. Runtime data is saved in a `data` folder beside the executable.

## 9. Screenshot Evidence

Insert the supplied screenshots in this section before final submission:

### Screenshot 1 — Dashboard Home

`screenshots/01-dashboard-home.png`

*Caption: AGENT-MITM-X dashboard showing the local research lab and scenario controls.*

### Screenshot 2 — Experiment Result

`screenshots/02-experiment-result.png`

*Caption: Experiment result showing agent messages, gateway integrity status, and evaluator output.*

## 10. Safety and Limitations

- The agents are deterministic demo components, not real LLMs.
- The scenarios use synthetic CI data only.
- No arbitrary URL, repository, shell command, or network target is accepted.
- A changed message is not automatically proof of a successful prompt injection.
- The project is intended for local research and classroom demonstration, not production deployment.
- Shared-host authentication, live model adapters, and production CI integration are outside the current scope.

## 11. Conclusion

AGENT-MITM-X demonstrates a repeatable and safe method for examining agent-to-agent prompt-injection boundaries. The project shows why untrusted content should remain data, why provenance must be preserved, and why signed structured messages and independent evidence checks are useful defensive controls.

