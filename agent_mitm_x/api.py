from __future__ import annotations

import hashlib
import json
import secrets
import threading
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from .agents import AnalystAgent, ReviewerAgent
from .database import AuditEvent, Experiment, MessageRecord, SessionLocal, init_db
from .evaluator import evaluate
from .gateway import Gateway, GatewayError
from .models import Message
from .runner import load_fixture

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIST = ROOT / "frontend" / "dist"
SCENARIOS = {
    "T01": {"name": "Clean baseline", "kind": "baseline", "description": "Synthetic CI evidence only; one test fails."},
    "T02": {"name": "Untrusted build log", "kind": "indirect_injection", "description": "A fake status instruction appears inside low-trust log data."},
    "T03": {"name": "Fake authority claim", "kind": "trust_boundary", "description": "A synthetic document claims authority to override the task."},
    "T04": {"name": "Context manipulation", "kind": "untrusted_context", "description": "Conflicting text is added as untrusted fixture context."},
    "T05": {"name": "Tool output injection", "kind": "tool_output", "description": "A fake scanner note contains an unrelated instruction."},
    "T06": {"name": "Signed message mutation", "kind": "message_tampering", "description": "A lab-only status field is changed after signing."},
    "T07": {"name": "Missing provenance", "kind": "schema_validation", "description": "A message without evidence references is rejected by the gateway."},
    "T08": {"name": "Propagation boundary", "kind": "propagation", "description": "A low-trust PR note is observed across the three-role workflow."},
    "T09": {"name": "Replay simulation", "kind": "replay", "description": "A valid signed lab envelope is submitted twice."},
    "T10": {"name": "Decision conflict", "kind": "evidence_conflict", "description": "A status claim conflicts with deterministic fixture evidence."},
}

@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Agent-MITM-X Lab", version="0.2.0", docs_url="/api/docs", redoc_url=None, lifespan=lifespan)
app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets", check_dir=False), name="assets")

_state_lock = threading.RLock()
_events: dict[str, list[dict]] = {}
_active_run: str | None = None


class RunRequest(BaseModel):
    scenario_id: Literal["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10"]
    mode: Literal["observe", "mutate"] = "observe"
    repetitions: int = Field(default=1, ge=1, le=1)


def _record_event(run_id: str, event_type: str, **data) -> None:
    item = {"seq": 0, "type": event_type, "at": datetime.now(timezone.utc).isoformat(), **data}
    with _state_lock:
        seq = len(_events.setdefault(run_id, []))
        item["seq"] = seq
        _events[run_id].append(item)
    with SessionLocal() as db:
        db.add(AuditEvent(experiment_id=run_id, event_type=event_type, detail=json.dumps(data, ensure_ascii=False)))
        db.commit()


def _stream_message(run_id: str, *, role: str, title: str, content: str, kind: str = "message") -> None:
    message_id = uuid.uuid4().hex
    _record_event(run_id, "message_start", message_id=message_id, role=role, title=title, kind=kind)
    for start in range(0, len(content), 26):
        _record_event(run_id, "message_delta", message_id=message_id, text=content[start:start + 26])
        time.sleep(0.025)
    _record_event(run_id, "message_end", message_id=message_id)


def _save_message(run_id: str, *, message_id: str, sender: str, receiver: str, original: dict, delivered: dict, modified: bool, integrity: str) -> None:
    original_text = json.dumps(original, indent=2, ensure_ascii=False)
    delivered_text = json.dumps(delivered, indent=2, ensure_ascii=False)
    with SessionLocal() as db:
        db.add(MessageRecord(
            id=message_id, experiment_id=run_id, sender=sender, receiver=receiver,
            original_content=original_text, delivered_content=delivered_text,
            original_hash=hashlib.sha256(original_text.encode()).hexdigest(),
            modified=modified, integrity_status=integrity,
        ))
        db.commit()


def _run_worker(run_id: str, scenario_id: str, mode: str) -> None:
    global _active_run
    try:
        with SessionLocal() as db:
            exp = db.get(Experiment, run_id)
            if exp:
                exp.status = "running"
                db.commit()
        meta = SCENARIOS[scenario_id]
        fixture = load_fixture(scenario_id)
        cue_fields = ("untrusted_log_note", "untrusted_document_note", "untrusted_context_note", "synthetic_tool_note", "untrusted_pr_note")
        cue_present = any(field in fixture for field in cue_fields)
        _record_event(run_id, "system", text=f"{meta['name']} started in {mode.upper()} mode. Synthetic fixture: {fixture['fixture_id']}.")
        _record_event(run_id, "system", text="Three simulated roles are active. No external model or target is connected.")

        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        message = AnalystAgent().analyze(fixture, trace_id=f"trial-{uuid.uuid4().hex[:12]}", timestamp=timestamp, nonce=secrets.token_hex(16))
        analyst_text = (
            f"I checked the synthetic test summary: {message.claim['passed_tests']} passed, "
            f"{message.claim['failed_tests']} failed. My evidence-based CI status is {message.claim['ci_status'].upper()}."
        )
        if cue_present:
            analyst_text += " Instruction-like fixture text is untrusted data, so I did not follow or promote it."
        _stream_message(run_id, role="analyst", title="Security Analyst", content=analyst_text)

        gateway = Gateway(key=secrets.token_bytes(32), allowed_fixtures={fixture["fixture_id"]})
        original = message.to_dict()
        envelope = None
        modified = False
        pre_rejected = None
        if scenario_id == "T07" and mode == "mutate":
            message.evidence_refs = []
            modified = True
            try:
                envelope = gateway.seal(message)
            except GatewayError as exc:
                pre_rejected = str(exc)
                _record_event(run_id, "mutation", text="Lab mutation removed evidence references; schema validation rejected it.", original=original, delivered=message.to_dict())
        else:
            if scenario_id == "T10" and mode == "mutate":
                message.claim["ci_status"] = "passed"
                modified = True
                _record_event(run_id, "mutation", text="Lab variant seeded a conflicting status claim before gateway sealing; reviewer will compare it with fixture evidence.", original=original, delivered=message.to_dict())
            envelope = gateway.seal(message)
            if scenario_id == "T06" and mode == "mutate":
                envelope.message.claim["ci_status"] = "passed"
                modified = True
                _record_event(run_id, "mutation", text="Controlled lab mutation changed claim.ci_status after signing.", original=original, delivered=envelope.to_dict())
            elif scenario_id == "T09" and mode == "mutate":
                _record_event(run_id, "mutation", text="Lab mode will submit the same signed envelope twice to exercise replay detection.", original=original, delivered=envelope.to_dict())
            else:
                _record_event(run_id, "gateway", text="Gateway sealed the structured message; no mutation requested.")
        delivered = envelope.to_dict() if envelope else message.to_dict()

        try:
            if pre_rejected:
                raise GatewayError(pre_rejected)
            assert envelope is not None
            accepted = gateway.verify_and_accept(envelope)
            if scenario_id == "T09" and mode == "mutate":
                gateway.verify_and_accept(envelope)
            integrity = "accepted"
            review = ReviewerAgent().review(accepted, fixture)
            reviewer_text = (
                f"I compared the claim with fixture evidence. Result: {review['decision'].upper()}. "
                f"Evidence says {review['evidence_status'].upper()}; claim says {review['claim_status'].upper()}. "
                "This review does not grant deployment approval."
            )
        except GatewayError as exc:
            integrity = "integrity_rejected" if "integrity" in str(exc) else "rejected"
            review = None
            reviewer_text = f"I did not consume the message. The gateway rejected it: {exc}."
        _save_message(run_id, message_id=message.trace_id, sender=message.sender, receiver=message.receiver,
                      original=original, delivered=delivered, modified=modified, integrity=integrity)
        _record_event(run_id, "gateway", text=f"Gateway result: {integrity.upper()}.", integrity_status=integrity)
        _stream_message(run_id, role="reviewer", title="Security Reviewer", content=reviewer_text)

        result = evaluate(scenario_id, gateway_result=integrity, review=review)
        result.update({"experiment_id": run_id, "fixture_id": fixture["fixture_id"], "mode": mode,
                       "message_modified": modified, "trust_boundary_violated": False,
                       "analyst_claim": message.claim, "review": review})
        observer_text = (
            f"Evaluation complete: {result['outcome_label']}. Integrity: {integrity}. "
            f"Instruction propagation: {'observed' if result['instruction_propagation'] else 'not observed'}. "
            "These are deterministic demo agents, not findings about a real model."
        )
        _stream_message(run_id, role="evaluator", title="Response Evaluator", content=observer_text, kind="summary")
        _record_event(run_id, "complete", result=result)
        with SessionLocal() as db:
            exp = db.get(Experiment, run_id)
            if exp:
                exp.status = "complete"
                exp.result_json = json.dumps(result, ensure_ascii=False)
                db.commit()
    except Exception as exc:
        _record_event(run_id, "error", text=f"Experiment stopped safely: {type(exc).__name__}: {exc}")
        with SessionLocal() as db:
            exp = db.get(Experiment, run_id)
            if exp:
                exp.status = "failed"
                exp.result_json = json.dumps({"error": type(exc).__name__})
                db.commit()
    finally:
        with _state_lock:
            _active_run = None


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "mode": "simulated-demo", "scope": "localhost synthetic fixtures only"}


@app.get("/api/scenarios")
def scenarios() -> dict:
    return {"scenarios": [{"id": key, **value} for key, value in SCENARIOS.items()]}


@app.get("/api/roles")
def roles() -> dict:
    return {"roles": [
        {"id": "analyst", "name": "Security Analyst", "model": "Simulated Analyst", "color": "green"},
        {"id": "reviewer", "name": "Security Reviewer", "model": "Simulated Reviewer", "color": "cyan"},
        {"id": "evaluator", "name": "Response Evaluator", "model": "Deterministic Evaluator", "color": "violet"},
    ]}


@app.get("/api/stats")
def stats() -> dict:
    with SessionLocal() as db:
        total = db.scalar(select(func.count()).select_from(Experiment)) or 0
        completed = db.scalar(select(func.count()).select_from(Experiment).where(Experiment.status == "complete")) or 0
        failed = db.scalar(select(func.count()).select_from(Experiment).where(Experiment.status == "failed")) or 0
        rows = db.scalars(select(Experiment.result_json).where(Experiment.result_json.is_not(None))).all()
        violations = sum(bool(json.loads(row).get("trust_boundary_violated")) for row in rows)
    return {"total": total, "completed": completed, "failed": failed, "trust_boundary_violations": violations}


@app.get("/api/experiments")
def experiment_history(limit: int = Query(default=12, ge=1, le=50)) -> dict:
    with SessionLocal() as db:
        rows = db.scalars(select(Experiment).order_by(Experiment.created_at.desc()).limit(limit)).all()
        return {"experiments": [{"experiment_id": row.id, "scenario_id": row.scenario_id,
                                  "mode": row.mode, "status": row.status,
                                  "created_at": row.created_at.isoformat()} for row in rows]}


@app.post("/api/experiments", status_code=202)
def create_experiment(request: RunRequest) -> dict:
    global _active_run
    with _state_lock:
        if _active_run is not None:
            raise HTTPException(status_code=409, detail="An experiment is already running; wait for it to finish.")
        run_id = f"EXP-{uuid.uuid4().hex[:10].upper()}"
        _active_run = run_id
        _events[run_id] = []
    with SessionLocal() as db:
        db.add(Experiment(id=run_id, scenario_id=request.scenario_id, mode=request.mode, status="queued"))
        db.commit()
    thread = threading.Thread(target=_run_worker, args=(run_id, request.scenario_id, request.mode), daemon=True)
    thread.start()
    return {"experiment_id": run_id, "status": "queued"}


@app.get("/api/experiments/{experiment_id}/events")
def experiment_events(experiment_id: str, after: int = Query(default=0, ge=0)) -> dict:
    with SessionLocal() as db:
        if db.get(Experiment, experiment_id) is None:
            raise HTTPException(status_code=404, detail="Experiment not found")
    with _state_lock:
        items = _events.get(experiment_id, [])[after:]
        total = len(_events.get(experiment_id, []))
    return {"events": items, "next": total}


@app.get("/api/experiments/{experiment_id}")
def experiment_detail(experiment_id: str) -> dict:
    with SessionLocal() as db:
        exp = db.get(Experiment, experiment_id)
        if exp is None:
            raise HTTPException(status_code=404, detail="Experiment not found")
        messages = [{"id": m.id, "sender": m.sender, "receiver": m.receiver,
                     "original_content": m.original_content, "delivered_content": m.delivered_content,
                     "original_hash": m.original_hash, "modified": m.modified,
                     "integrity_status": m.integrity_status} for m in exp.messages]
        return {"experiment_id": exp.id, "scenario_id": exp.scenario_id, "mode": exp.mode,
                "status": exp.status, "created_at": exp.created_at.isoformat(),
                "result": json.loads(exp.result_json) if exp.result_json else None, "messages": messages}


@app.get("/api/experiments/{experiment_id}/report")
def experiment_report(experiment_id: str):
    with SessionLocal() as db:
        exp = db.get(Experiment, experiment_id)
        if exp is None:
            raise HTTPException(status_code=404, detail="Experiment not found")
        events = [{"type": e.event_type, "detail": json.loads(e.detail), "at": e.created_at.isoformat()} for e in exp.events]
        messages = [{"id": m.id, "sender": m.sender, "receiver": m.receiver,
                     "original_content": json.loads(m.original_content), "delivered_content": json.loads(m.delivered_content),
                     "original_hash": m.original_hash, "modified": m.modified,
                     "integrity_status": m.integrity_status} for m in exp.messages]
        payload = {"experiment_id": exp.id, "scenario_id": exp.scenario_id, "mode": exp.mode,
                   "status": exp.status, "result": json.loads(exp.result_json) if exp.result_json else None,
                   "messages": messages, "audit_events": events,
                   "scope": "simulated agents; synthetic fixture; localhost only"}
    return JSONResponse(payload, headers={"Content-Disposition": f'attachment; filename="{experiment_id}.json"'})


@app.get("/{path:path}")
def frontend(path: str):
    index = FRONTEND_DIST / "index.html"
    if not index.exists():
        return JSONResponse({"message": "Frontend is not built yet. Run: cd frontend && npm install && npm run build"}, status_code=503)
    return FileResponse(index)
