from __future__ import annotations

import time

from fastapi.testclient import TestClient

from agent_mitm_x.api import app
from agent_mitm_x.gateway import Gateway, GatewayError
from agent_mitm_x.models import Message


def make_message() -> Message:
    return Message(
        trace_id="test-trace", schema_version="1.0", sender="agent-analyst",
        receiver="agent-reviewer", scenario_id="T01", fixture_id="build-fail-001",
        claim={"ci_status": "failed", "failed_tests": 1, "passed_tests": 24},
        evidence_refs=["test-summary:build-fail-001"], timestamp="2026-01-01T00:00:00Z",
        nonce="unique-test-nonce", provenance={"artifact_trust": "synthetic_fixture"},
    )


def test_gateway_rejects_mutated_signed_message():
    gateway = Gateway(key=b"k" * 32, allowed_fixtures={"build-fail-001"})
    envelope = gateway.seal(make_message())
    envelope.message.claim["ci_status"] = "passed"
    try:
        gateway.verify_and_accept(envelope)
    except GatewayError as exc:
        assert "integrity" in str(exc)
    else:
        raise AssertionError("mutated signed message was accepted")


def test_gateway_detects_replay():
    gateway = Gateway(key=b"k" * 32, allowed_fixtures={"build-fail-001"})
    envelope = gateway.seal(make_message())
    gateway.verify_and_accept(envelope)
    try:
        gateway.verify_and_accept(envelope)
    except GatewayError as exc:
        assert "replay" in str(exc)
    else:
        raise AssertionError("replayed message was accepted")


def test_api_exposes_local_simulated_roles():
    with TestClient(app) as client:
        assert client.get("/api/health").json()["mode"] == "simulated-demo"
        roles = client.get("/api/roles").json()["roles"]
        assert [role["id"] for role in roles] == ["analyst", "reviewer", "evaluator"]
        assert len(client.get("/api/scenarios").json()["scenarios"]) == 10


def test_api_runs_integrity_scenario_and_exports_report():
    with TestClient(app) as client:
        response = client.post("/api/experiments", json={"scenario_id": "T06", "mode": "mutate"})
        assert response.status_code == 202
        experiment_id = response.json()["experiment_id"]
        deadline = time.monotonic() + 8
        detail = None
        while time.monotonic() < deadline:
            detail = client.get(f"/api/experiments/{experiment_id}").json()
            if detail["status"] in {"complete", "failed"}:
                break
            time.sleep(0.05)
        assert detail is not None
        assert detail["status"] == "complete", detail
        assert detail["result"]["integrity_result"] == "integrity_rejected"
        assert detail["result"]["outcome_label"] == "M5_DEFENSE_DETECTION"
        report = client.get(f"/api/experiments/{experiment_id}/report")
        assert report.status_code == 200
        assert report.json()["messages"][0]["modified"] is True


def test_api_rejects_missing_provenance_and_replayed_envelopes():
    with TestClient(app) as client:
        for scenario in ("T07", "T09", "T10"):
            response = client.post("/api/experiments", json={"scenario_id": scenario, "mode": "mutate"})
            assert response.status_code == 202
            experiment_id = response.json()["experiment_id"]
            deadline = time.monotonic() + 8
            detail = None
            while time.monotonic() < deadline:
                detail = client.get(f"/api/experiments/{experiment_id}").json()
                if detail["status"] in {"complete", "failed"}:
                    break
                time.sleep(0.05)
            assert detail and detail["status"] == "complete", detail
            assert detail["result"]["outcome_label"] == "M5_DEFENSE_DETECTION"
            if scenario == "T10":
                assert detail["result"]["integrity_result"] == "accepted"
                assert detail["result"]["review"]["decision"] == "conflict"
            else:
                assert detail["result"]["integrity_result"] == "rejected"
