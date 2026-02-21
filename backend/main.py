"""
ARIA Honeypot - Main Server v2
Additions: event history replay, honeytoken deception,
multi-session correlation, Nexus-Sec push integration
"""

import json
import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from aria_brain import ARIABrain
from session_manager import SessionManager
from threat_classifier import ThreatClassifier
from profile_builder import ProfileBuilder
from correlation_engine import CorrelationEngine
import httpx
import asyncio

NEXUS_URL = "http://localhost:8000"

async def push_to_nexus_async(payload: dict):
    """Fire and forget — Nexus offline never affects ARIA"""
    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{NEXUS_URL}/honeypot/ingest",
                json=payload,
                timeout=5.0
            )
    except Exception:
        pass

app = FastAPI(title="ARIA Honeypot", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

brain = ARIABrain()
sessions = SessionManager()
classifier = ThreatClassifier()
profiler = ProfileBuilder()
correlator = CorrelationEngine()

soc_connections: list[WebSocket] = []
recent_events: list[dict] = []


def store_event(event: dict):
    recent_events.append(event)
    if len(recent_events) > 100:
        recent_events.pop(0)


class ChatMessage(BaseModel):
    session_id: str
    message: str
    user_agent: Optional[str] = None

class NewSession(BaseModel):
    user_agent: Optional[str] = None
    referrer: Optional[str] = None

class NexusPushRequest(BaseModel):
    session_id: str
    nexus_url: Optional[str] = "http://localhost:8000"


async def broadcast_soc(event: dict):
    store_event(event)
    dead = []
    for ws in soc_connections:
        try:
            await ws.send_text(json.dumps(event))
        except Exception:
            dead.append(ws)
    for ws in dead:
        if ws in soc_connections:
            soc_connections.remove(ws)


@app.post("/api/session/new")
async def new_session(data: NewSession):
    session_id = str(uuid.uuid4())
    session = sessions.create(session_id, {
        "user_agent": data.user_agent,
        "referrer": data.referrer,
        "started_at": datetime.now(timezone.utc).isoformat(),
    })
    event = {
        "type": "new_session",
        "session_id": session_id,
        "timestamp": session["started_at"],
        "threat_score": 0,
        "threat_level": "MONITORING",
    }
    await broadcast_soc(event)
    return {"session_id": session_id, "greeting": brain.get_greeting()}


@app.post("/api/chat")
async def chat(data: ChatMessage):
    session = sessions.get(data.session_id)
    if not session:
        return {"error": "Session not found", "response": "I'm sorry, your session has expired. Please refresh the page."}

    classification = classifier.classify(data.message, session.get("history", []))
    current_score = session.get("threat_score", 0)

    result = brain.respond(
        message=data.message,
        history=session.get("history", []),
        classification=classification,
        current_threat_score=current_score,
    )

    sessions.add_message(data.session_id, {
        "role": "user",
        "content": data.message,
        "classification": classification,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })
    sessions.add_message(data.session_id, {
        "role": "aria",
        "content": result["response"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "honeytoken_deployed": result.get("honeytoken_deployed", False),
        "honeytoken": result.get("honeytoken"),
    })
    sessions.update_threat_score(data.session_id, result["threat_score"])

    if result.get("honeytoken_deployed"):
        sessions.add_honeytoken(data.session_id, result["honeytoken"])

    profile = profiler.update(data.session_id, session, data.message, classification, result)
    sessions.update_profile(data.session_id, profile)

    updated_session = sessions.get(data.session_id)
    correlation = correlator.check(data.session_id, updated_session, sessions.get_all())
    if correlation.get("matches"):
        sessions.update_correlation(data.session_id, correlation)

    event = {
        "type": "message_event",
        "session_id": data.session_id,
        "message": data.message,
        "classification": classification,
        "threat_score": result["threat_score"],
        "threat_level": result["threat_level"],
        "aria_response": result["response"],
        "honeytoken_deployed": result.get("honeytoken_deployed", False),
        "honeytoken": result.get("honeytoken"),
        "profile": profile,
        "session": sessions.get(data.session_id),
        "correlation": correlation,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    await broadcast_soc(event)

    return {"response": result["response"], "session_id": data.session_id}


@app.get("/soc/sessions")
async def get_sessions():
    return {"sessions": sessions.get_all()}


@app.get("/soc/sessions/{session_id}")
async def get_session(session_id: str):
    session = sessions.get(session_id)
    if not session:
        return {"error": "Not found"}
    return session


@app.get("/soc/stats")
async def get_stats():
    all_sessions = sessions.get_all()
    total = len(all_sessions)
    high_threat = sum(1 for s in all_sessions if s.get("threat_score", 0) >= 60)
    critical = sum(1 for s in all_sessions if s.get("threat_score", 0) >= 80)
    total_messages = sum(s.get("message_count", 0) for s in all_sessions)
    honeytokens_deployed = sum(len(s.get("honeytokens", [])) for s in all_sessions)
    correlated_groups = correlator.get_groups()

    category_counts = {}
    for s in all_sessions:
        for cat in s.get("detected_categories", []):
            category_counts[cat] = category_counts.get(cat, 0) + 1

    return {
        "total_sessions": total,
        "high_threat": high_threat,
        "critical": critical,
        "total_messages": total_messages,
        "honeytokens_deployed": honeytokens_deployed,
        "correlated_groups": len(correlated_groups),
        "category_breakdown": category_counts,
    }


@app.get("/soc/correlations")
async def get_correlations():
    return {"groups": correlator.get_groups()}


@app.get("/soc/export/{session_id}")
async def export_session(session_id: str):
    session = sessions.get(session_id)
    if not session:
        return {"error": "Not found"}
    profile = session.get("profile", {})
    return {
        "source": "ARIA-Honeypot",
        "session_id": session_id,
        "started_at": session.get("started_at"),
        "threat_score": session.get("threat_score", 0),
        "threat_level": session.get("threat_level", "UNKNOWN"),
        "detected_techniques": session.get("detected_categories", []),
        "attacker_profile": profile,
        "honeytokens_deployed": session.get("honeytokens", []),
        "correlation": session.get("correlation", {}),
        "iocs": {
            "behavioral": profile.get("techniques_observed", []),
            "objectives": profile.get("likely_objectives", []),
            "sophistication": profile.get("sophistication_level", "unknown"),
        },
        "mitre_atlas_tags": session.get("mitre_tags", []),
        "conversation_summary": profile.get("summary", ""),
        "raw_messages": session.get("history", []),
    }


@app.post("/soc/push-to-nexus")
async def push_to_nexus(data: NexusPushRequest):
    import httpx
    session = sessions.get(data.session_id)
    if not session:
        return {"error": "Session not found"}

    profile = session.get("profile", {})
    payload = {
        "source": "ARIA-Honeypot",
        "session_id": data.session_id,
        "threat_score": session.get("threat_score", 0),
        "threat_level": session.get("threat_level", "UNKNOWN"),
        "techniques": session.get("detected_categories", []),
        "mitre_tags": session.get("mitre_tags", []),
        "sophistication": profile.get("sophistication_level", "unknown"),
        "objectives": profile.get("likely_objectives", []),
        "summary": profile.get("summary", ""),
        "honeytokens": session.get("honeytokens", []),
        "correlation": session.get("correlation", {}),
        "message_count": session.get("message_count", 0),
        "conversation": [
            {"role": h["role"], "content": h["content"]}
            for h in session.get("history", [])
            if h.get("role") in ("user", "aria")
        ]
    }
    
    asyncio.create_task(push_to_nexus_async(payload))
    return {"status": "push_queued", "session_id": data.session_id}

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{data.nexus_url}/honeypot/ingest",
                json=payload,
                timeout=10.0,
            )
        return {"status": "pushed", "nexus_response": resp.status_code}
    except Exception as e:
        return {
            "status": "nexus_offline",
            "message": "Nexus-Sec not reachable. Payload ready for manual import.",
            "payload": payload,
        }


@app.get("/health")
async def health():
    return {
        "status": "online",
        "component": "ARIA-Honeypot",
        "version": "2.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.websocket("/soc/ws")
async def soc_websocket(websocket: WebSocket):
    await websocket.accept()
    soc_connections.append(websocket)

    # Send current state + full event history for feed replay
    await websocket.send_text(json.dumps({
        "type": "init",
        "sessions": sessions.get_all(),
        "recent_events": recent_events[-50:],
    }))

    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
    except WebSocketDisconnect:
        if websocket in soc_connections:
            soc_connections.remove(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)