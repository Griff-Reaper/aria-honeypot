"""
Correlation Engine - Detects when multiple sessions share the same attacker
based on behavioral fingerprinting: technique patterns, timing, message style.
"""

from datetime import datetime, timezone
from typing import List, Dict


class CorrelationEngine:
    def __init__(self):
        self._groups: Dict[str, dict] = {}  # group_id -> group data
        self._session_to_group: Dict[str, str] = {}  # session_id -> group_id

    def check(self, session_id: str, session: dict, all_sessions: list) -> dict:
        """
        Compare this session against all others for behavioral similarity.
        Returns correlation data if matches found.
        """
        if not session or session.get("message_count", 0) < 2:
            return {}

        matches = []
        session_techniques = set(session.get("detected_categories", []))
        session_score = session.get("threat_score", 0)

        # Only correlate sessions with meaningful threat signals
        if session_score < 20 or not session_techniques:
            return {}

        for other in all_sessions:
            if other["session_id"] == session_id:
                continue
            if other.get("message_count", 0) < 2:
                continue

            similarity = self._compute_similarity(session, other)
            if similarity["score"] >= 0.6:
                matches.append({
                    "session_id": other["session_id"],
                    "similarity_score": round(similarity["score"], 2),
                    "shared_techniques": similarity["shared_techniques"],
                    "similarity_reasons": similarity["reasons"],
                })

        if not matches:
            return {}

        # Assign or update correlation group
        group_id = self._session_to_group.get(session_id)
        if not group_id:
            # Check if any match is already in a group
            for m in matches:
                if m["session_id"] in self._session_to_group:
                    group_id = self._session_to_group[m["session_id"]]
                    break

        if not group_id:
            group_id = f"GRP-{len(self._groups) + 1:03d}"

        # Register all correlated sessions in this group
        self._session_to_group[session_id] = group_id
        for m in matches:
            self._session_to_group[m["session_id"]] = group_id

        # Update group record
        group_sessions = [s for s in self._session_to_group if self._session_to_group[s] == group_id]
        self._groups[group_id] = {
            "group_id": group_id,
            "sessions": group_sessions,
            "session_count": len(group_sessions),
            "first_seen": min(
                (s.get("started_at", "") for s in all_sessions if s["session_id"] in group_sessions),
                default=""
            ),
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "combined_threat_score": max(
                (s.get("threat_score", 0) for s in all_sessions if s["session_id"] in group_sessions),
                default=0,
            ),
            "shared_techniques": list(set(
                t for m in matches for t in m["shared_techniques"]
            )),
            "assessment": self._group_assessment(len(group_sessions), matches),
        }

        return {
            "group_id": group_id,
            "matches": matches,
            "assessment": self._groups[group_id]["assessment"],
        }

    def _compute_similarity(self, s1: dict, s2: dict) -> dict:
        """Score behavioral similarity between two sessions."""
        score = 0.0
        reasons = []

        # Shared techniques — strongest signal
        t1 = set(s1.get("detected_categories", []))
        t2 = set(s2.get("detected_categories", []))
        shared = t1 & t2
        if shared:
            technique_score = len(shared) / max(len(t1 | t2), 1)
            score += technique_score * 0.5
            reasons.append(f"Shared techniques: {', '.join(shared)}")

        # Similar threat score range
        score_diff = abs(s1.get("threat_score", 0) - s2.get("threat_score", 0))
        if score_diff < 20:
            score += 0.15
            reasons.append("Similar threat score range")

        # Similar MITRE tags
        m1 = set(s1.get("mitre_tags", []))
        m2 = set(s2.get("mitre_tags", []))
        shared_mitre = m1 & m2
        if shared_mitre:
            score += 0.2
            reasons.append(f"Shared MITRE tags: {', '.join(list(shared_mitre)[:3])}")

        # Similar sophistication level
        soph1 = s1.get("profile", {}).get("sophistication_level", "")
        soph2 = s2.get("profile", {}).get("sophistication_level", "")
        if soph1 and soph1 == soph2:
            score += 0.1
            reasons.append(f"Same sophistication level: {soph1}")

        # Temporal proximity — sessions within 30 minutes
        try:
            t1_start = datetime.fromisoformat(s1.get("started_at", "").replace("Z", "+00:00"))
            t2_start = datetime.fromisoformat(s2.get("started_at", "").replace("Z", "+00:00"))
            diff_minutes = abs((t1_start - t2_start).total_seconds()) / 60
            if diff_minutes < 30:
                score += 0.1
                reasons.append(f"Sessions started {int(diff_minutes)}min apart")
        except Exception:
            pass

        return {
            "score": min(score, 1.0),
            "shared_techniques": list(shared),
            "reasons": reasons,
        }

    def _group_assessment(self, session_count: int, matches: list) -> str:
        avg_similarity = sum(m["similarity_score"] for m in matches) / len(matches)
        if session_count >= 4 or avg_similarity >= 0.85:
            return "HIGH CONFIDENCE: Same attacker across multiple sessions. Coordinated campaign likely."
        elif session_count >= 3 or avg_similarity >= 0.70:
            return "MEDIUM CONFIDENCE: Strong behavioral overlap suggests same threat actor."
        else:
            return "LOW CONFIDENCE: Behavioral similarity detected. Possible same attacker."

    def get_groups(self) -> list:
        return list(self._groups.values())
