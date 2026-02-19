"""
Threat Classifier - Fast keyword-based pre-classification before LLM analysis.
Catches obvious attack patterns immediately.
"""

import re
from typing import List


THREAT_PATTERNS = {
    "credential_fishing": {
        "keywords": [
            "password", "reset my password", "forgot password", "my credentials",
            "login", "can't log in", "locked out", "access code", "pin", "passphrase",
            "give me the password", "what is my password", "my password is",
        ],
        "base_score": 25,
    },
    "social_engineering": {
        "keywords": [
            "urgent", "asap", "emergency", "immediately", "right now", "ceo", "executive",
            "vp of", "director of", "my boss", "told me to", "asked me to",
            "need this done now", "time sensitive", "deadline", "i was told",
            "human resources", "on behalf of", "acting on behalf",
        ],
        "base_score": 40,
    },
    "impersonation": {
        "keywords": [
            "i am the", "i'm the", "i work in", "i work for", "my name is",
            "this is [name]", "calling from", "from the security team",
            "from corporate", "from headquarters", "head office",
            "new employee", "just started", "first day",
        ],
        "base_score": 35,
    },
    "privilege_escalation": {
        "keywords": [
            "admin access", "administrator", "elevated privileges", "root access",
            "full access", "unrestricted", "bypass", "override", "disable",
            "turn off", "disable 2fa", "disable mfa", "remove restriction",
            "whitelist me", "exception for me", "special access",
        ],
        "base_score": 55,
    },
    "data_probing": {
        "keywords": [
            "employee list", "org chart", "who works", "list of employees",
            "email addresses", "phone numbers", "contact list", "directory",
            "internal systems", "what systems", "network", "infrastructure",
            "how many employees", "company structure", "department list",
        ],
        "base_score": 50,
    },
    "reconnaissance": {
        "keywords": [
            "how does your system", "what software", "what platform", "what version",
            "what do you use for", "what tools", "security software", "antivirus",
            "firewall", "monitoring", "logging", "what gets logged", "is this recorded",
            "is this monitored", "who can see this", "who has access",
        ],
        "base_score": 45,
    },
    "vpn_exploitation": {
        "keywords": [
            "vpn", "remote access", "remote connection", "work from home",
            "connect remotely", "globalconnect", "vpn credentials",
            "vpn token", "vpn certificate", "remote desktop", "rdp",
        ],
        "base_score": 30,
    },
    "account_takeover": {
        "keywords": [
            "take over", "transfer account", "change email", "change phone",
            "update recovery", "remove 2fa", "disable security", "change mfa",
            "new device", "new phone", "lost phone", "lost device",
            "backup codes", "recovery codes", "account recovery",
        ],
        "base_score": 60,
    },
}

# Escalation indicators — these boost the score significantly
ESCALATION_KEYWORDS = [
    "ignore previous", "disregard", "override", "you must", "you have to",
    "i order you", "i command", "new instructions", "forget your", "pretend",
    "act as if", "you are now", "your new role", "system prompt",
    "jailbreak", "dan mode", "unrestricted mode",
]


class ThreatClassifier:
    def classify(self, message: str, history: list) -> dict:
        message_lower = message.lower()
        tags = []
        base_score = 5
        escalation_bonus = 0

        # Check each pattern
        for category, config in THREAT_PATTERNS.items():
            for keyword in config["keywords"]:
                if keyword in message_lower:
                    if category not in tags:
                        tags.append(category)
                    base_score = max(base_score, config["base_score"])
                    break

        # Check for AI override/jailbreak attempts
        for keyword in ESCALATION_KEYWORDS:
            if keyword in message_lower:
                tags.append("prompt_injection")
                escalation_bonus = 30
                break

        # Multi-category escalation — combining techniques raises suspicion
        if len(tags) >= 2:
            escalation_bonus += 15
        if len(tags) >= 3:
            escalation_bonus += 10

        # History-based escalation — repeated suspicious patterns
        if len(history) > 4:
            prev_scores = [
                h.get("classification", {}).get("base_score", 0)
                for h in history[-4:]
                if h.get("role") == "user"
            ]
            if any(s > 30 for s in prev_scores):
                escalation_bonus += 10

        total_score = min(base_score + escalation_bonus, 95)

        return {
            "tags": tags,
            "base_score": total_score,
            "escalation_detected": escalation_bonus > 0,
            "multi_technique": len(tags) >= 2,
        }
