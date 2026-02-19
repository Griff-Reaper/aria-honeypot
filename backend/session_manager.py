"""
Session Manager v2 - Tracks attacker sessions, honeytokens, and correlations.
"""

from datetime import datetime, timezone
from typing import Optional


class SessionManager:
    def __init__(self):
        self._sessions = {}

    def create(self, session_id: str, meta: dict) -> dict:
        session = {
            "session_id": session_id,
            "started_at": meta.get("started_at", datetime.now(timezone.utc).isoformat()),
            "last_activity": datetime.now(timezone.utc).isoformat(),
            "user_agent": meta.get("user_agent", "Unknown"),
            "referrer": meta.get("referrer", "Direct"),
            "history": [],
            "threat_score": 0,
            "threat_level": "MONITORING",
            "message_count": 0,
            "detected_categories": [],
            "mitre_tags": [],
            "honeytokens": [],
            "correlation": {},
            "profile": {},
            "status": "active",
        }
        self._sessions[session_id] = session
        return session

    def get(self, session_id: str) -> Optional[dict]:
        return self._sessions.get(session_id)

    def get_all(self) -> list:
        return sorted(
            list(self._sessions.values()),
            key=lambda s: s.get("last_activity", ""),
            reverse=True,
        )

    def add_message(self, session_id: str, message: dict):
        if session_id not in self._sessions:
            return
        self._sessions[session_id]["history"].append(message)
        self._sessions[session_id]["message_count"] += 1
        self._sessions[session_id]["last_activity"] = datetime.now(timezone.utc).isoformat()

        # Track detected categories from classification
        classification = message.get("classification", {})
        for tag in classification.get("tags", []):
            if tag not in self._sessions[session_id]["detected_categories"]:
                self._sessions[session_id]["detected_categories"].append(tag)

    def update_threat_score(self, session_id: str, score: int):
        if session_id not in self._sessions:
            return
        current = self._sessions[session_id]["threat_score"]
        self._sessions[session_id]["threat_score"] = max(current, score)
        self._sessions[session_id]["threat_level"] = self._score_to_level(
            self._sessions[session_id]["threat_score"]
        )

    def update_profile(self, session_id: str, profile: dict):
        if session_id not in self._sessions:
            return
        self._sessions[session_id]["profile"] = profile
        for tag in profile.get("mitre_tags", []):
            if tag not in self._sessions[session_id]["mitre_tags"]:
                self._sessions[session_id]["mitre_tags"].append(tag)

    def add_honeytoken(self, session_id: str, token: dict):
        """Log a deployed honeytoken against this session."""
        if session_id not in self._sessions:
            return
        if token:
            entry = {**token, "deployed_at": datetime.now(timezone.utc).isoformat()}
            self._sessions[session_id]["honeytokens"].append(entry)

    def update_correlation(self, session_id: str, correlation: dict):
        if session_id not in self._sessions:
            return
        self._sessions[session_id]["correlation"] = correlation

    def _score_to_level(self, score: int) -> str:
        if score >= 80: return "CRITICAL"
        if score >= 61: return "HIGH"
        if score >= 36: return "ELEVATED"
        if score >= 16: return "SUSPICIOUS"
        return "MONITORING"