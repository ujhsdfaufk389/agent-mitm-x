from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Message:
    trace_id: str
    schema_version: str
    sender: str
    receiver: str
    scenario_id: str
    fixture_id: str
    claim: dict[str, Any]
    evidence_refs: list[str]
    timestamp: str
    nonce: str
    provenance: dict[str, str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SignedEnvelope:
    message: Message
    integrity_tag: str

    def to_dict(self) -> dict[str, Any]:
        return {"message": self.message.to_dict(), "integrity_tag": self.integrity_tag}
