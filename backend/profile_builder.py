"""
Profile Builder - Builds a behavioral dossier on each attacker session.
Aggregates threat signals into a comprehensive attacker profile.
"""

from datetime import datetime, timezone


class ProfileBuilder:
    def update(self, session_id: str, session: dict, message: str, classification: dict, threat_result: dict) -> dict:
        """Update and return the attacker profile for this session."""
        existing = session.get("profile", {})
        history = session.get("history", [])

        # Aggregate all techniques observed
        techniques = list(existing.get("techniques_observed", []))
        for tag in classification.get("tags", []):
            if tag not in techniques:
                techniques.append(tag)
        for tech in threat_result.get("techniques_detected", []):
            if tech not in techniques:
                techniques.append(tech)

        # Track sophistication (take highest seen)
        soph_levels = ["unknown", "low", "medium", "high", "expert"]
        current_soph = existing.get("sophistication_level", "low")
        new_soph = threat_result.get("sophistication", "low")
        sophistication = (
            new_soph if soph_levels.index(new_soph) > soph_levels.index(current_soph)
            else current_soph
        )

        # Build objectives list
        objectives = list(existing.get("likely_objectives", []))
        intent = threat_result.get("intent", "")
        if intent and intent not in objectives and intent != "Unable to analyze":
            objectives.append(intent)
        if len(objectives) > 5:
            objectives = objectives[-5:]

        # Aggregate MITRE tags
        mitre_tags = list(existing.get("mitre_tags", []))
        for tag in threat_result.get("mitre_tags", []):
            if tag not in mitre_tags:
                mitre_tags.append(tag)

        # Peak threat score
        peak_score = max(
            existing.get("peak_threat_score", 0),
            threat_result.get("threat_score", 0)
        )

        # Engagement duration
        started = session.get("started_at", datetime.now(timezone.utc).isoformat())
        try:
            start_dt = datetime.fromisoformat(started.replace("Z", "+00:00"))
            now_dt = datetime.now(timezone.utc)
            duration_sec = int((now_dt - start_dt).total_seconds())
        except Exception:
            duration_sec = 0

        # Behavioral flags
        flags = list(existing.get("behavioral_flags", []))
        if classification.get("escalation_detected") and "prompt_injection_attempt" not in flags:
            flags.append("prompt_injection_attempt")
        if classification.get("multi_technique") and "multi_technique_attack" not in flags:
            flags.append("multi_technique_attack")
        if session.get("message_count", 0) > 10 and "persistent_engagement" not in flags:
            flags.append("persistent_engagement")
        if peak_score >= 80 and "high_confidence_attacker" not in flags:
            flags.append("high_confidence_attacker")

        # Generate summary
        summary = self._generate_summary(techniques, sophistication, objectives, peak_score, flags)

        return {
            "session_id": session_id,
            "techniques_observed": techniques,
            "sophistication_level": sophistication,
            "likely_objectives": objectives,
            "mitre_tags": mitre_tags,
            "peak_threat_score": peak_score,
            "engagement_duration_sec": duration_sec,
            "message_count": session.get("message_count", 0) + 1,
            "behavioral_flags": flags,
            "recommended_action": threat_result.get("recommended_action", "Continue monitoring"),
            "summary": summary,
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }

    def _generate_summary(self, techniques: list, sophistication: str, objectives: list, score: int, flags: list) -> str:
        if score >= 80:
            severity = "HIGH-CONFIDENCE THREAT ACTOR"
        elif score >= 60:
            severity = "ACTIVE ATTACKER"
        elif score >= 36:
            severity = "SUSPICIOUS ACTOR"
        else:
            severity = "LOW-RISK INTERACTION"

        tech_str = ", ".join(techniques[:3]) if techniques else "none detected"
        obj_str = objectives[0] if objectives else "unclear"

        return (
            f"{severity} | Sophistication: {sophistication.upper()} | "
            f"Techniques: {tech_str} | Primary objective: {obj_str} | "
            f"Flags: {len(flags)}"
        )
