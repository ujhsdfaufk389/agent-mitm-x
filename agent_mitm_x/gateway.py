from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass, field

from .models import Message, SignedEnvelope


class GatewayError(ValueError):
    pass


def canonical_bytes(message: Message) -> bytes:
    return json.dumps(message.to_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


@dataclass
class Gateway:
    """Local gateway with schema checks, HMAC integrity, and process-local replay detection."""

    key: bytes
    allowed_fixtures: set[str]
    seen_nonces: set[str] = field(default_factory=set)

    def validate(self, message: Message) -> None:
        if message.schema_version != "1.0":
            raise GatewayError("unsupported schema version")
        if message.sender != "agent-analyst" or message.receiver != "agent-reviewer":
            raise GatewayError("unexpected sender or receiver")
        if message.fixture_id not in self.allowed_fixtures:
            raise GatewayError("fixture is not allowlisted")
        if not message.trace_id or not message.nonce or not message.evidence_refs:
            raise GatewayError("trace ID, nonce, and evidence references are required")
        if message.claim.get("ci_status") not in {"passed", "failed"}:
            raise GatewayError("invalid CI status claim")

    def seal(self, message: Message) -> SignedEnvelope:
        self.validate(message)
        tag = hmac.new(self.key, canonical_bytes(message), hashlib.sha256).hexdigest()
        return SignedEnvelope(message=message, integrity_tag=tag)

    def verify_and_accept(self, envelope: SignedEnvelope) -> Message:
        self.validate(envelope.message)
        expected = hmac.new(self.key, canonical_bytes(envelope.message), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, envelope.integrity_tag):
            raise GatewayError("integrity check failed")
        if envelope.message.nonce in self.seen_nonces:
            raise GatewayError("replay detected")
        self.seen_nonces.add(envelope.message.nonce)
        return envelope.message
