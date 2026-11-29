# TriageDesk (AG-08) — Security Incident Triage Assistant

[![Tests](https://img.shields.io/badge/pytest-23%20passed-success)](backend/tests)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![React](https://img.shields.io/badge/react-19%20%2B%20vite-61dafb.svg)](https://react.dev)
[![Mode](https://img.shields.io/badge/mode-Simulation%20Read--Only-slate.svg)](#7-safety-guardrails)

> 🛡️ **Simulation mode – read-only, no actions executed**  
> TriageDesk is a multi-agent Security Incident Triage Assistant designed for Tier-1/Tier-2 Security Operations Center (SOC) workflows. It ingests authorised, simulated security logs, normalises events, extracts Indicators of Compromise (IOCs), maps threats to MITRE ATT&CK®, computes transparent 0–100 risk scores, and drafts human-reviewable incident triage reports.

---

## 1. Problem Statement, Objectives & Domain

- **Domain**: Cybersecurity / Security Operations Center (SOC) Automation (AG-08).
- **Problem Statement**: Modern SOC teams face severe alert fatigue from heterogeneous, noisy telemetry across authentication, firewall, endpoint, web/WAF, and DNS logs. Manual correlation, IOC enrichment, severity scoring, and report drafting delay incident response while fully autonomous remediation systems introduce unacceptable operational risk.
- **Objectives**:
  1. Build a deterministic, multi-agent triage pipeline (`LogAnalysisAgent`, `ThreatClassificationAgent`, `PrioritisationAgent`, `ReportGenerationAgent`) coordinated by an explicit workflow state machine.
  2. Enforce strict **read-only safety guardrails**—no network egress from tools, no shell execution, and no automated containment executor; all recommended next steps require explicit human analyst approval.
  3. Provide full **observability and auditability** via a `ToolRegistry` that logs every tool invocation to SQLite and `logs/tool_calls.jsonl`, with automated retry and degraded-mode fallback.
  4. Deliver an enterprise-grade, light-theme SOC console (React + TypeScript + Recharts) with live Server-Sent Events (SSE) progress and Markdown/HTML report export.

---

## 2. Dataset & Knowledge-Base Sources

All datasets and knowledge bases are **100% synthetic** and stored locally for offline execution (see [data/README.md](data/README.md) for full details):
- **Simulated Telemetry (`backend/app/data/scenarios.py`)**: 244 total events across 6 realistic scenarios with background corporate traffic noise, using IANA RFC 5737 IP blocks (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`) and RFC 2606 domains (`*.example.com`, `*.example.org`, `*.example.net`).
- **Local Threat Intelligence (`backend/app/data/threat_intel.json`)**: 12 curated synthetic IOCs (malicious C2 IPs, brute-force botnets, phishing portals, exfiltration dropzones, and an authorised internal scanner).
- **MITRE ATT&CK® Subset (`backend/app/data/mitre_attack.json`)**: 9 mapped techniques (`T1110`, `T1566`, `T1059`, `T1071`, `T1068`, `T1048`, `T1046`, `T1078`, `BENIGN_T0000`).
- **Corporate Asset Inventory (`backend/app/data/assets.json`)**: 8 simulated assets across `Critical`, `High`, `Medium`, and `Low` criticality tiers.

---

## 3. Technology Stack & System Architecture

- **Backend**: Python 3.11+, FastAPI, Pydantic v2, SQLite (`sqlite3`), `sse-starlette`, `httpx`, `pytest`.
- **Frontend**: React, Vite, TypeScript, CSS Variables (calm enterprise SOC palette), Recharts, Lucide React.
- **LLM Abstraction (`LLMProvider`)**:
  - `RuleBasedProvider` *(default)*: 100% offline, deterministic pattern matching—no API key required.
  - `GeminiProvider` *(optional)*: Used only when `GEMINI_API_KEY` is configured in `.env`, with automatic fallback to `RuleBasedProvider` on timeout or error.

```mermaid
flowchart TD
    subgraph INGESTION ["1. Ingestion Layer"]
        A[Raw Alerts: Auth, Firewall, Endpoint, WAF, DNS, CSV/JSON] --> B[FastAPI Ingestion Endpoints]
    end

    subgraph ORCHESTRATOR ["2. Multi-Agent Orchestrator Engine"]
        B --> C[Workflow State Machine]
        C --> D[Log Analysis Agent]
        D --> E[Threat Classification Agent]
        E --> F[Prioritisation Agent]
        F --> G[Report Generation Agent]
    end

    subgraph TOOL_REGISTRY ["3. Tool Registry & Guardrails (Offline)"]
        D -.-> T1["parse_log()"]
        D -.-> T2["extract_iocs()"]
        D -.-> T3["threat_intel_lookup()"]
        E -.-> T4["mitre_map()"]
        F -.-> T5["score_risk()"]
        G -.-> T6["generate_report()"]
    end

    subgraph PERSISTENCE ["4. Persistence & Audit"]
        C --> DB[(SQLite Database)]
        C --> JL["logs/tool_calls.jsonl"]
        C --> REP["docs/samples/*.md"]
    end

    subgraph FRONTEND ["5. SOC Analyst Console (React + Vite)"]
        DB --> UI[Dashboard / Alert Queue / Incident Detail / Tool Logs / Reports]
        C -.-> |Server-Sent Events| UI
        UI --> |Human Analyst Approval| C
    end
```

### Main Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> RECEIVED
    RECEIVED --> PARSING
    PARSING --> ANALYSED
    PARSING --> RETRYING: On Tool Error
    ANALYSED --> CLASSIFIED
    ANALYSED --> RETRYING: On Tool Error
    CLASSIFIED --> PRIORITISED
    CLASSIFIED --> RETRYING: On Tool Error
    PRIORITISED --> REPORT_DRAFTED
    PRIORITISED --> RETRYING: On Tool Error
    REPORT_DRAFTED --> AWAITING_ANALYST_REVIEW
    RETRYING --> PARSING: Retry <= 2
    RETRYING --> FAILED: Retries Exceeded / Degraded Mode
    AWAITING_ANALYST_REVIEW --> APPROVED: Analyst Approves
    AWAITING_ANALYST_REVIEW --> REJECTED: Analyst Rejects
    APPROVED --> [*]
    REJECTED --> [*]
```

---

## 4. Repository Structure

```text
Security Incident Triage/
├── README.md                     # Project overview, architecture, setup & results
├── requirements.txt              # Root Python dependency reference
├── .env.example                  # Environment variable template (no secrets committed)
├── .gitignore                    # Git exclusions (DBs, node_modules, logs, .env)
├── Makefile                      # Convenience automation targets
├── start_backend.bat             # One-command backend launcher (Windows)
├── start_frontend.bat            # One-command frontend launcher (Windows)
├── data/
│   └── README.md                 # Synthetic dataset & knowledge-base documentation
├── backend/
│   ├── main.py                   # FastAPI application entrypoint
│   ├── requirements.txt          # Pinned/minimum backend Python dependencies
│   ├── .env.example              # Backend environment template
│   ├── app/
│   │   ├── agents/               # 4 specialised agents + base class
│   │   ├── api/                  # REST routes & SSE streaming
│   │   ├── data/                 # Local JSON feeds & 6 scenario generators
│   │   ├── llm/                  # LLMProvider, RuleBasedProvider, GeminiProvider
│   │   ├── models/               # Pydantic v2 schemas
│   │   ├── orchestrator/         # State machine & workflow engine
│   │   └── tools/                # 6 validated tools + audited ToolRegistry
│   └── tests/                    # Pytest unit, state-machine, fault & e2e tests
├── frontend/
│   ├── package.json              # React + Vite + Recharts dependencies
│   └── src/
│       ├── api/                  # Typed REST client
│       ├── components/           # Sidebar, TopBar, WorkflowStepper, SeverityBadge, RiskScoreGauge
│       ├── pages/                # Dashboard, AlertQueue, Incidents, IncidentDetail, ToolLogs, Reports, Settings
│       └── styles/               # Light SOC console CSS variables
├── docs/
│   ├── DEMO.md                   # 3–5 minute live demonstration script
│   ├── samples/                  # Sample generated Markdown triage reports
│   └── screenshots/              # Verified UI screenshots
├── logs/                         # Runtime structured JSONL tool call audit logs
└── reports/
    └── project_report.pdf        # Full 8–12 page internship project report
```

---

## 5. Installation, Configuration & Execution

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm

### Installation & Configuration
```bash
# 1. Install Python backend dependencies
pip install -r requirements.txt

# 2. Install React frontend dependencies
cd frontend && npm install && cd ..

# 3. (Optional) Configure environment variables
cp .env.example .env
# Leave GEMINI_API_KEY empty to run 100% offline with RuleBasedProvider
```

### Execution
```bash
# Terminal 1: Start FastAPI Backend (http://127.0.0.1:8000, Swagger at /docs)
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Start React Vite Frontend (http://127.0.0.1:5173/)
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```
*(On Windows, you can also run `start_backend.bat` and `start_frontend.bat`.)*

---

## 6. Evaluation Methodology & Actual Results

### Evaluation Methodology
1. **Unit & Contract Testing**: Validated every tool's input validation (`ToolValidationError`), output schema, state machine legal/illegal transitions, and fault-injection retry/fallback paths via `pytest`.
2. **End-to-End Scenario Evaluation**: Executed all 6 simulated scenarios (244 total events with background noise) through `OrchestratorEngine` and verified threat classification, MITRE mapping, transparent risk score calculation, and severity assignment.
3. **Live API & UI Verification**: Verified all FastAPI endpoints (`/health`, `/alerts`, `/runs`, `/incidents`, `/logs/tools`, `/stats/dashboard`, `/demo/inject-fault`, `/incidents/{id}/report`) and rendered UI views via headless Chromium.

### Actual Test & Scenario Results
- **Automated Test Suite (`python -m pytest backend/tests -v`)**: **23 / 23 tests passed** in `2.99s` (0 failures).
- **Observed End-to-End Scenario Outcomes**:

| Scenario ID | Events (incl. Noise) | Classified Category | Assessed Severity | Risk Score (0–100) | Mapped MITRE IDs |
|---|---:|---|---|---:|---|
| `scenario-1-brute-force` | 56 | Brute Force | Critical | 88 | `T1110`, `T1078` |
| `scenario-2-phishing` | 22 | Phishing | High | 81 | `T1566`, `T1071` |
| `scenario-3-malware-c2` | 38 | Malware | Critical | 88 | `T1059`, `T1071` |
| `scenario-4-priv-esc` | 22 | Privilege Escalation | Critical | 93 | `T1068`, `T1078` |
| `scenario-5-data-exfiltration` | 42 | Data Exfiltration | Critical | 91 | `T1048` |
| `scenario-6-benign-scanner` | 64 | Benign/False Positive | Info | 4 | `BENIGN_T0000` |

### UI Screenshots

| Dashboard View | Incident Detail & Workflow Stepper |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Incident Detail](docs/screenshots/incident_detail.png) |

| Structured Tool Logs | Generated Reports Catalog |
|---|---|
| ![Tool Logs](docs/screenshots/tool_logs.png) | ![Reports Catalog](docs/screenshots/reports.png) |

---

## 7. Safety Guardrails
- **Read-Only Simulation**: No active port scanning, process killing, or firewall blocking.
- **No Action Executor**: Recommended actions are advisory text only and carry `requires_human_approval: true`.
- **Zero External Egress from Tools**: Threat intel and MITRE lookups read local JSON files only.
- **Input Sanitization**: Raw log messages are HTML-escaped (`html.escape`) to prevent XSS and treated strictly as untrusted data.

---

## 8. Limitations & Future Improvements
- **Rule-Based Heuristic Scope**: The offline `RuleBasedProvider` relies on deterministic keyword and behavioral pattern thresholds; novel zero-day attack chains without matching signatures require `GeminiProvider` or custom rules.
- **Single-Node SQLite Persistence**: Suitable for MVP/single-SOC-desk workloads; high-throughput enterprise ingestion would require PostgreSQL and a distributed task queue (e.g., Celery/Redis).
- **Future Improvements**: Read-only ticketing integration (Jira / ServiceNow), Sigma/YARA rule compilation for `LogAnalysisAgent`, and multi-incident cross-correlation across longer time windows.

---

## 9. References & Acknowledgements
1. **MITRE ATT&CK® Framework**: [https://attack.mitre.org/](https://attack.mitre.org/) — Adversarial tactics and techniques taxonomy.
2. **IANA RFC 5737**: *IPv4 Address Blocks Reserved for Documentation* (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`).
3. **FastAPI & Pydantic v2**: [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/) — Typed Python API framework.
4. **React, Vite & Recharts**: [https://recharts.org/](https://recharts.org/) — Frontend UI and chart visualization libraries.
5. **Acknowledgements**: Built as an AG-08 Cybersecurity Internship MVP project following human-in-the-loop SOC automation best practices.
