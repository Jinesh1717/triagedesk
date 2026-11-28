# TriageDesk 3-5 Minute Demonstration Script

This script walks through the end-to-end capabilities of **TriageDesk**: an autonomous Security Incident Triage Assistant designed for Tier-1/Tier-2 SOC operations.

---

## 🛡️ Key Safety Notice Before Demo
- **Read-Only Simulation**: All telemetry uses simulated RFC 5737 IP ranges (`198.51.100.0/24`, `203.0.113.0/24`, `192.0.2.0/24`) and dummy domains (`*.example.com`).
- **No Disruptive Actions**: Recommended containment actions are strictly non-executable text proposals requiring human analyst validation (`requires_human_approval: true`). No action executor exists.

---

## Step 1: System Launch & Architecture Overview (Minute 0:00 - 0:45)
1. **Start Backend**:
   ```bash
   # Terminal 1
   cd backend
   python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
   ```
2. **Start Frontend**:
   ```bash
   # Terminal 2
   cd frontend
   npm run dev -- --host 127.0.0.1 --port 5173
   ```
3. Open `http://127.0.0.1:5173/` in your browser.
4. Observe the persistent top-bar badge:
   `🛡️ Simulation mode – read-only, no actions executed`.
5. Point out the enterprise SOC theme: calm palette (Navy `#1F3A5F`, Slate borders, muted severity pills).

---

## Step 2: Load Simulated Attack Scenarios (Minute 0:45 - 1:30)
1. In the top bar, click the **Scenario Selector** dropdown:
   - `1. SSH/RDP Brute Force with Compromise`
   - `2. Phishing Email & Credential Harvest`
   - `3. Malware Execution with C2 Beaconing`
   - `4. Database Root Privilege Escalation`
   - `5. Off-Hours Large Data Exfiltration`
   - `6. Benign IT Vulnerability Scan`
2. Select **`5. Off-Hours Large Data Exfiltration`** and click **Load Scenario**.
3. Watch the real-time toast notification appear as the orchestrator executes the triage pipeline.

---

## Step 3: Inspect Multi-Agent Pipeline & Workflow Stepper (Minute 1:30 - 2:30)
1. Click on the generated incident: **"Data Exfiltration on srv-file-share01"**.
2. Review the live 8-step Workflow Stepper:
   `RECEIVED` ➔ `PARSING` ➔ `ANALYSED` ➔ `CLASSIFIED` ➔ `PRIORITISED` ➔ `REPORT_DRAFTED` ➔ `AWAITING_ANALYST_REVIEW`
3. Click through the tabs:
   - **Timeline**: Review the correlated egress bursts during 3:00 AM off-hours.
   - **Evidence & IOCs**: Review extracted destination IPs (`203.0.113.45`) and local threat intel reputation matches (`MegaDrop_Exfil_Sim`).
   - **Classification**: Note the 95% confidence score and MITRE ATT&CK technique mapping: `T1048` (*Exfiltration Over Alternative Protocol*).
   - **Prioritisation**: Inspect the transparent mathematical formula:
     ```
     Risk = (Category: 95 × 35%) + (Asset: 80 × 30%) + (Confidence: 95% × 20%) + (Volume: 100 × 15%) = 91/100
     ```
   - **Agent Trace**: Observe execution metrics and confirmation of zero unhandled exceptions.

---

## Step 4: Demonstrate Fault Injection & Automated Retry (Minute 2:30 - 3:15)
1. Click the **Fault Injection: OFF** button in the top bar to toggle it **ON**.
2. Trigger **Run Triage** or load **`3. Malware Execution with C2 Beaconing`**.
3. Navigate to **Tool Logs** in the left sidebar:
   - Filter by tool: `threat_intel_lookup`.
   - Observe the **`RETRY`** log row: Attempt 1 caught a simulated injected fault, backed off, retried automatically, and transitioned to `SUCCESS`.
4. Note that if failures exceed maximum retries (2), the pipeline gracefully continues in **Degraded Mode**, clearly appending notice warnings in the draft report.
5. Toggle Fault Injection back **OFF**.

---

## Step 5: Human-in-the-Loop Review & Report Export (Minute 3:15 - 4:00)
1. Go to the **Triage Report & Actions** tab on an incident.
2. Highlight the **Recommended Actions**:
   - `ACT-EX-01`: Propose outbound egress termination.
   - Note the visible badge: `⚠️ Human Approval Required`.
3. Click the green **Approve Triage** button in the header.
   - Notice the status updates from `AWAITING_ANALYST_REVIEW` to `APPROVED`.
4. Click **Download .md** to save the formatted markdown report.
5. Click **Print / HTML** to preview the clean, executive-ready printable report.

---

## Summary of Results
| Scenario | Classified Threat | Assessed Severity | Risk Score | MITRE Technique |
|---|---|---|---|---|
| SSH/RDP Credential Stuffing | Brute Force | Critical | 85-92 / 100 | T1110, T1078 |
| Finance Spearphishing | Phishing | High | 68-76 / 100 | T1566, T1071 |
| Encoded PowerShell Beacon | Malware | High | 72-80 / 100 | T1059, T1071 |
| Production DB Sudo Abuse | Privilege Escalation | Critical | 88-94 / 100 | T1068, T1078 |
| 3.5GB 3:00 AM Cloud Egress | Data Exfiltration | Critical | 90-95 / 100 | T1048 |
| Security Operations Scanner | Benign/False Positive | Info | 4-10 / 100 | BENIGN_T0000 |
