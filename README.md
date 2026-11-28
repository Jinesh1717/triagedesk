# TriageDesk (AG-08) — Security Incident Triage Assistant

[![Tests](https://img.shields.io/badge/pytest-23%20passed-success)](backend/tests)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![React](https://img.shields.io/badge/react-19%20%2B%20vite-61dafb.svg)](https://react.dev)

> 🛡️ **Simulation mode – read-only, no actions executed**  
> TriageDesk is an automated security incident triage console powered by a collaborative multi-agent architecture. It ingests simulated telemetry, normalises events, extracts indicators of compromise, correlates behavioral patterns, computes transparent risk scores, and synthesizes structured incident reports with mandatory human-in-the-loop review.

---

## Architecture Diagram

```mermaid
flowchart TD
    subgraph INGESTION ["1. Ingestion Layer"]
        A[Raw Alerts: Syslog, JSON, CSV, WAF, DNS] --> B[FastAPI Ingestion Endpoint]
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
        D -.-> T3["threat_intel_lookup() (Local RFC 5737 JSON)"]
        E -.-> T4["mitre_map() (Local ATT&CK JSON)"]
        F -.-> T5["score_risk() (Deterministic Math)"]
        G -.-> T6["generate_report() (Markdown & HTML)"]
    end

    subgraph PERSISTENCE ["4. Persistence & Audit"]
        C --> DB[(SQLite Database)]
        C --> JL[logs/tool_calls.jsonl]
        C --> REP[docs/samples/*.md]
    end

    subgraph FRONTEND ["5. SOC Analyst Console (React + Vite)"]
        DB --> UI[Dashboard / Queue / Detail / Tool Logs]
        C -.-> |Server-Sent Events| UI
        UI --> |Human Analyst Approval| C
    end
```

---

## Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> RECEIVED
    RECEIVED --> PARSING
    PARSING --> ANALYSED
    PARSING --> RETRYING: On Error
    ANALYSED --> CLASSIFIED
    ANALYSED --> RETRYING: On Error
    CLASSIFIED --> PRIORITISED
    CLASSIFIED --> RETRYING: On Error
    PRIORITISED --> REPORT_DRAFTED
    PRIORITISED --> RETRYING: On Error
    REPORT_DRAFTED --> AWAITING_ANALYST_REVIEW
    RETRYING --> PARSING: Retry <= 2
    RETRYING --> FAILED: Retries Exceeded / Degraded Mode
    AWAITING_ANALYST_REVIEW --> APPROVED: Analyst Approves
    AWAITING_ANALYST_REVIEW --> REJECTED: Analyst Rejects
    APPROVED --> [*]
    REJECTED --> [*]
```

---

## Agent Roles & Tool Registry

| Agent Name | Primary Responsibility | Tools Invoked (via ToolRegistry) | Fallback & Retry Behavior |
|---|---|---|---|
| **Log Analysis Agent** | Normalises raw events, extracts IOCs, detects bursts, intervals, and data spikes | `parse_log`, `extract_iocs`, `threat_intel_lookup` | Skips malformed lines with warning, retries IOC lookup up to 2x with exponential backoff |
| **Threat Classification Agent** | Maps telemetry to 7 threat categories, assigns MITRE ATT&CK techniques, computes confidence | `mitre_map`, LLMProvider interface | Uses `RuleBasedProvider` by default (100% offline); falls back from Gemini on error or timeout |
| **Prioritisation Agent** | Correlates asset criticality, calculates transparent 0-100 risk score, ranks the triage queue | `score_risk` | Fallback to default Medium criticality if asset is unregistered |
| **Report Generation Agent** | Synthesizes executive summary, timeline, evidence, and non-executable recommended actions | `generate_report` | Strictly marks all next steps with `requires_human_approval: true` |
| **Orchestrator** | Owns state machine transitions, error recovery, SSE event broadcast, and SQLite logging | Coordinates agent pipeline | Max 2 retries per step; continues in degraded state if max retries exceeded |

---

## Transparent Risk Scoring Formula

The system computes a deterministic 0-100 risk score with full mathematical transparency:

$$\text{Risk Score} = \min\left(100, \text{round}\left(0.35 \times C + 0.30 \times A + 0.20 \times K + 0.15 \times V\right)\right)$$

Where:
- **$C$ (Category Weight)**: Data Exfil (95), Malware (90), PrivEsc (85), Phishing (75), Brute Force (70), Recon (40), Benign (5).
- **$A$ (Asset Criticality)**: Critical Tier-0 (100), High (80), Medium (55), Low (25).
- **$K$ (Classifier Confidence)**: 0 to 100%.
- **$V$ (Volume / Context Factor)**: Signal burst velocity and logarithmic volume factor (plus off-hours bonus).

*(Note: If classified as Benign/False Positive, the formula automatically dampens the score below 15, yielding an INFO severity.)*

---

## Safety Guardrails

1. **Strictly Read-Only**: No active scanning, port probing, packet generation, process killing, or IP blocking.
2. **No Action Executor**: The codebase contains **zero** execution components for host or network actions. Recommended actions are advisory text only.
3. **No External Egress**: Threat intelligence lookups and MITRE mappings query local offline JSON datasets.
4. **Prompt-Injection & XSS Safety**: All ingested log strings are escaped and treated strictly as untrusted data.
5. **Audited Tool Invocations**: Every tool call is logged to SQLite and written to `logs/tool_calls.jsonl` with duration, redacted input arguments, and output summaries.

---

## Quickstart

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm

### 1. Install Dependencies
```bash
# Backend dependencies
pip install -r backend/requirements.txt

# Frontend dependencies
cd frontend && npm install && cd ..
```

### 2. Run Backend & Frontend

**Option A: Using Convenience Scripts (Windows)**
```bash
# Terminal 1
start_backend.bat

# Terminal 2
start_frontend.bat
```

**Option B: Manual Commands**
```bash
# Terminal 1: FastAPI Backend
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Vite React Frontend
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

Navigate to `http://127.0.0.1:5173/` in your browser.

---

## Testing & Verification

Run the full pytest test suite (23 tests covering all tools, agents, state machine, fault injection retries, and end-to-end scenario validation):

```bash
python -m pytest backend/tests -v
```

### Test Suite Coverage
- `test_tools.py`: Unit tests for `parse_log`, `extract_iocs`, `threat_intel_lookup`, `mitre_map`, `score_risk`, and `generate_report`.
- `test_agents.py`: Unit tests for `LogAnalysisAgent`, `ThreatClassificationAgent`, `PrioritisationAgent`, and `ReportGenerationAgent`.
- `test_state_machine.py`: Legal and illegal transition tests.
- `test_retry_fallback.py`: Simulated fault injection, retry with backoff, and Gemini-to-RuleBased fallback.
- `test_scenarios_e2e.py`: End-to-end multi-agent triage verification across all 6 scenarios.

---

## Screenshots & Visual Inspection

| Dashboard View | Incident Detail & Stepper |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Incident Detail](docs/screenshots/incident_detail.png) |

| Structured Tool Logs | Generated Reports Catalog |
|---|---|
| ![Tool Logs](docs/screenshots/tool_logs.png) | ![Reports Catalog](docs/screenshots/reports.png) |

---

## Demonstration Script

See [docs/DEMO.md](docs/DEMO.md) for a complete 3-5 minute demonstration walkthrough covering:
1. Scenario loading
2. Live multi-agent execution
3. Inspecting mathematical score breakdowns
4. Fault injection and automated retry demonstration
5. Human-in-the-loop report review and HTML/Markdown export

---

## Limitations & Future Work
- **SOAR Integration**: Future integration with read-only ticketing backends (Jira Service Desk, ServiceNow).
- **YARA / Sigma Rule Ingestion**: Support for compiling live Sigma rules into local regex scanners.
- **Distributed Agents**: Expanding orchestrator execution to Celery/Redis for multi-worker parallel triage.
