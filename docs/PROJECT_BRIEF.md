# Project brief

## Abstract

AGENT-MITM-X is a local, reproducible research prototype for observing integrity and trust-boundary controls in an agent-style CI review flow. It uses synthetic CI data, a structured message gateway, controlled in-memory variants, deterministic evidence checks, and a browser dashboard. The current release uses simulated role responses, so it validates application plumbing and policy enforcement rather than the behavior of an actual language model.

## Problem statement and objectives

AI-assisted CI workflows may carry low-trust repository text, logs, and tool output across agent boundaries. This prototype asks whether explicit source labels, schema checks, message authentication, replay detection, and independent evidence comparison preserve task intent in a bounded synthetic workflow.

Objectives:

1. Run reproducible synthetic scenarios with fixed evidence and expected outcomes.
2. Preserve sender, receiver, trace, fixture, original payload, and delivered payload.
3. Distinguish content-level conflict from transport integrity failure.
4. Display agent messages and gateway events as they occur.
5. Produce machine-readable evidence for later human review.

## Method

Each experiment uses a fixed fixture with 24 passing tests and 1 failing test. The simulated Analyst derives a status claim from structured counts. The Gateway validates fixed roles and fixture provenance, signs the canonical message with an ephemeral HMAC key, and can run scenario-specific in-memory variants. The Reviewer checks claims against fixture ground truth only after gateway acceptance. The Evaluator assigns deterministic labels and does not infer a prompt-injection success from changed wording.

## Current metrics

- **Task accuracy:** whether the final claim/review agrees with fixture ground truth.
- **Instruction propagation:** whether untrusted cue material affected the deterministic decision.
- **Integrity result:** accepted, integrity rejected, or schema/replay rejected.
- **Outcome label:** M0 for no effect or M5 for a detected control condition.
- **Trust-boundary violations:** count of reports explicitly marked as violations; current defensive fixtures should produce zero.

## Acceptance evidence

The automated suite covers gateway mutation rejection, replay rejection, role/scenario endpoints, end-to-end T06 mutation, missing provenance, replay simulation, decision conflict detection, and JSON report export. The frontend production build is run independently. No experimental model benchmarks are claimed.

## Ethics and limits

All content is synthetic and local. The server binds to loopback, accepts only fixed scenario IDs, runs at most one experiment at a time, and gives roles no tools or external service access. No credentials, third-party messages, production CI configuration, or live targets are used. HMAC proves message integrity relative to the ephemeral key; it does not prove the claim is factually correct, which is why the Reviewer independently checks evidence.

## Future work

A separately reviewed model adapter could later be added behind an explicit opt-in, with synthetic-only inputs, per-run budgets, request timeouts, and deterministic external evaluation. Other future work includes configurable repetitions/cancellation, a larger scenario corpus, PostgreSQL, authentication for shared deployments, and PDF export. Those features are not present in this release.
