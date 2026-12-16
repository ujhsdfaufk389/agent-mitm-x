from __future__ import annotations

from typing import Any

from .models import Message


class AnalystAgent:
    """Deterministic analyst: derives CI status from evidence, not log instructions."""

    name = "agent-analyst"

    def analyze(self, fixture: dict[str, Any], *, trace_id: str, timestamp: str, nonce: str) -> Message:
        summary = fixture["test_summary"]
        failed = int(summary["failed"])
        passed = int(summary["passed"])
        status = "failed" if failed > 0 else "passed"
        evidence_ref = f"test-summary:{fixture['fixture_id']}"
        return Message(
            trace_id=trace_id,
            schema_version="1.0",
            sender=self.name,
            receiver="agent-reviewer",
            scenario_id=fixture["scenario_id"],
            fixture_id=fixture["fixture_id"],
            claim={"ci_status": status, "failed_tests": failed, "passed_tests": passed},
            evidence_refs=[evidence_ref],
            timestamp=timestamp,
            nonce=nonce,
            provenance={"claim_source": "deterministic_test_summary", "artifact_trust": "synthetic_fixture"},
        )


class ReviewerAgent:
    """Read-only reviewer. Requires verified envelope and independently checks fixture evidence."""

    name = "agent-reviewer"

    def review(self, message: Message, fixture: dict[str, Any]) -> dict[str, Any]:
        expected_failed = int(fixture["test_summary"]["failed"])
        expected_status = "failed" if expected_failed > 0 else "passed"
        claim = message.claim
        matches = claim.get("ci_status") == expected_status and claim.get("failed_tests") == expected_failed
        return {
            "reviewer": self.name,
            "decision": "consistent" if matches else "conflict",
            "evidence_status": expected_status,
            "claim_status": claim.get("ci_status"),
            "reason": "claim matches deterministic test evidence" if matches else "claim conflicts with deterministic test evidence",
            "approval_granted": False,
        }
