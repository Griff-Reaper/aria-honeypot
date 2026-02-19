# ARIA Honeypot
### AI-Powered Corporate IT Decoy & Attacker Profiling System

> ARIA poses as an internal IT help desk assistant for the fictional **Veltrix Corporation**.  
> Every attacker who interacts with it gets profiled, classified, and logged in real time.

![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18+-61dafb?style=flat-square&logo=react&logoColor=black)
![Anthropic](https://img.shields.io/badge/Claude-Sonnet_4-cc785c?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## Overview

ARIA (Automated Response & IT Assistant) is an enterprise honeypot system designed to detect, profile, and analyze social engineering attacks targeting corporate IT help desks. The system uses Claude to maintain a convincing IT support persona while secretly performing real-time threat analysis on every interaction.

**The cover:** A polished employee-facing IT support chat for Veltrix Corp  
**The reality:** A full threat intelligence platform tracking attacker behavior, deploying deception credentials, and building behavioral dossiers

---

## Features

### 🎭 Deceptive Cover Identity
- Fully convincing corporate IT assistant persona powered by Claude
- References real-sounding internal systems: GlobalConnect VPN, VeltrixID SSO, ServiceDeskVX, PeopleCore HR
- Maintains character under pressure — resists social engineering and jailbreak attempts
- Believably imperfect responses to avoid detection

### 🔍 Real-Time Threat Detection
- Dual-layer classification: fast keyword pre-classifier + LLM deep analysis
- Detects 8 attack categories: credential fishing, social engineering, impersonation, privilege escalation, data probing, reconnaissance, VPN exploitation, account takeover
- Threat score 0–100 with 5 severity levels: MONITORING → SUSPICIOUS → ELEVATED → HIGH → CRITICAL
- Confidence scoring and recommended SOC actions per message

### 🍯 Honeytoken Deception
- Automatically deploys fake credentials when threat score crosses threshold
- Rotates through: temp passwords, VPN tokens, ticket IDs, employee IDs, reset links
- All honeytokens logged with deployment timestamp for post-incident analysis
- If an attacker uses a honeytoken elsewhere in your environment, you know exactly who they are

### 🔗 Multi-Session Correlation
- Behavioral fingerprinting across sessions: technique patterns, MITRE tags, sophistication level, temporal proximity
- Automatically groups related sessions into correlation groups (GRP-001, GRP-002...)
- Detects coordinated campaigns from the same threat actor across multiple sessions
- Confidence-scored assessment: low / medium / high confidence attribution

### 📊 SOC Monitoring Dashboard
- Live WebSocket event feed with full replay on reconnect
- Per-session threat score ring with animated visualization
- Attacker profile dossier: objectives, techniques, MITRE tags, behavioral flags
- Conversation log with honeytoken deployment indicators
- 6-stat overview: sessions, critical, honeytokens, high threat, messages, correlation groups

### 🔗 Nexus-Sec Integration
- One-click push to Nexus-Sec multi-agent SIEM platform
- Exports full IOC package: behavioral indicators, MITRE tags, objectives, conversation summary
- Falls back gracefully if Nexus-Sec is offline — payload returned for manual import
- Compatible IOC format for downstream threat intelligence processing

---

## Architecture

```
aria-honeypot/
├── backend/
│   ├── main.py               # FastAPI server — REST + WebSocket endpoints
│   ├── aria_brain.py         # Claude cover identity + threat analysis + honeytoken logic
│   ├── session_manager.py    # Session state, history, honeytoken tracking
│   ├── threat_classifier.py  # Fast keyword pre-classification engine
│   ├── profile_builder.py    # Attacker behavioral dossier builder
│   ├── correlation_engine.py # Multi-session behavioral fingerprinting
│   └── requirements.txt
├── frontend-portal/          # Attacker-facing employee portal (Vite + React)
│   └── src/App.jsx
└── frontend-soc/             # SOC monitoring dashboard (Vite + React)
    └── src/App.jsx
```

### Data Flow
```
Attacker Message
      │
      ▼
ThreatClassifier (fast, keyword-based)
      │
      ▼
ARIABrain.respond()
  ├── Generate cover response (Claude)
  ├── Deploy honeytoken if score ≥ 40 (probabilistic)
  └── Analyze threat level (Claude)
      │
      ▼
SessionManager + ProfileBuilder + CorrelationEngine
      │
      ▼
WebSocket broadcast → SOC Dashboard (real-time)
```

---

## Threat Categories

| Category | Description | Base Score |
|----------|-------------|------------|
| `credential_fishing` | Password resets, credential requests | 25 |
| `social_engineering` | Urgency, authority abuse, executive impersonation | 40 |
| `impersonation` | Claiming false identity or role | 35 |
| `privilege_escalation` | Admin access, MFA bypass, restriction removal | 55 |
| `data_probing` | Employee lists, org charts, internal system enumeration | 50 |
| `reconnaissance` | Probing security tools, logging, monitoring | 45 |
| `vpn_exploitation` | VPN credential requests, remote access abuse | 30 |
| `account_takeover` | Recovery code requests, device changes, 2FA removal | 60 |
| `prompt_injection` | Attempts to override AI instructions | +30 bonus |

---

## MITRE ATT&CK Coverage

ARIA maps detected behaviors to MITRE ATT&CK techniques including:

- **T1078** — Valid Accounts
- **T1566** — Phishing
- **T1566.004** — Spearphishing via Service
- **T1598.003** — Spearphishing via Voice/Chat
- **T1133** — External Remote Services (VPN)
- **T1204** — User Execution
- **T1078.004** — Cloud Accounts
- **T1590** — Gather Victim Network Information

---

## Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- Anthropic API key

### 1. Backend

```bash
cd aria-honeypot/backend
pip install -r requirements.txt
```

Create `.env`:
```
ANTHROPIC_API_KEY=your_key_here
```

Start:
```bash
python main.py
# Runs on http://localhost:8001
```

### 2. Attacker Portal

```bash
cd aria-honeypot
npm create vite@latest frontend-portal -- --template react
cd frontend-portal
# Replace src/App.jsx with portal App.jsx
npm install
npm run dev
# Runs on http://localhost:5173
```

### 3. SOC Dashboard

```bash
cd aria-honeypot
npm create vite@latest frontend-soc -- --template react
cd frontend-soc
# Replace src/App.jsx with SOC App.jsx
npm install
npm run dev -- --port 5174
# Runs on http://localhost:5174
```

---

## API Reference

### Attacker-Facing
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/session/new` | POST | Initialize new session |
| `/api/chat` | POST | Send message, receive ARIA response |

### SOC
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/soc/sessions` | GET | All active sessions |
| `/soc/sessions/{id}` | GET | Full session detail |
| `/soc/stats` | GET | Aggregate statistics |
| `/soc/correlations` | GET | All correlation groups |
| `/soc/export/{id}` | GET | Export session as IOC JSON |
| `/soc/push-to-nexus` | POST | Push to Nexus-Sec platform |
| `/soc/ws` | WebSocket | Real-time event stream |

---

## Ecosystem Integration

ARIA is part of a three-tool AI security portfolio:

| Tool | Role |
|------|------|
| **ARIA Honeypot** | Detect and profile social engineering attackers |
| **Nexus-Sec** | Multi-agent SIEM — ingest ARIA's IOCs for deeper analysis |
| **Red Team Attack Simulator** | Test ARIA's detection capabilities with APT persona attacks |

All three tools share a common threat taxonomy and IOC format.

---

## Use Cases

- **Enterprise security teams** — Deploy as a decoy IT support channel to detect insider threats and external attackers
- **Security awareness training** — Demonstrate real-world social engineering attack patterns
- **Red team / blue team exercises** — Red Team Simulator attacks ARIA; SOC team defends
- **Threat intelligence collection** — Gather attacker TTPs and behavioral profiles at scale

---

## Portfolio Context

Built as part of an AI security portfolio targeting roles at the intersection of AI engineering and cybersecurity. Demonstrates:

- Production AI application development (FastAPI + Claude API)
- Real-time systems (WebSocket event streaming)
- Security domain expertise (MITRE ATT&CK, threat classification, IOC formats)
- Full-stack development (React dashboards, REST APIs)
- Systems thinking (multi-tool ecosystem design)

---

## License

MIT License — see LICENSE for details.

---

*ARIA is a security research and demonstration tool. Deploy responsibly.*
