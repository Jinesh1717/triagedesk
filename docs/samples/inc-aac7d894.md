# Security Incident Triage Report: Privilege Escalation on srv-prod-app01.corp.internal

> 🛡️ **Simulation mode – read-only, no actions executed**
> All findings, indicators, and recommended actions were evaluated in a controlled, non-disruptive triage sandbox.

**Incident ID:** `inc-aac7d894`  
**Generated:** 2026-11-28 06:11:53 UTC  
**Classification:** **Privilege Escalation**  
**Assessed Severity:** **Critical** (`87/100 Risk Score`)  

---

## 1. Executive Summary
Execution telemetry reveals low-privilege service account invoking local exploitation mechanisms (sudoedit/kernel exploit) and transitioning UID to root followed by credential file reads.

## 2. Risk Assessment & Transparent Scoring Rationale
- **Formula:** Risk = (Category: 85 × 35%) + (Asset: 80 × 30%) + (Confidence: 96% × 20%) + (Volume: 91 × 15%) = 87/100
- **Category Weight:** 85.0/100
- **Asset Criticality Weight:** 80.0/100
- **Detection Confidence:** 96.0%
- **Signal Volume / Burst Weight:** 91.1/100

## 3. MITRE ATT&CK Mapping
| Technique ID | Technique Name | Tactic | Description |
|---|---|---|---|
| `T1068` | Exploitation for Privilege Escalation | Privilege Escalation | Adversaries may exploit software vulnerabilities in an attempt to elevate privileges. |
| `T1078` | Valid Accounts | Defense Evasion | Adversaries may obtain and abuse credentials of existing accounts as a means of gaining Initial Access, Persistence, Privilege Escalation, or Defense Evasion. |

## 4. Affected Asset Inventory
| Asset ID | Hostname | IP Address | Criticality | Owner | Role |
|---|---|---|---|---|---|
| `srv-prod-app01` | `srv-prod-app01.corp.internal` | `10.0.1.20` | **High** | Core Web Services | Public-facing API and customer checkout service |
| `ws-finance-042` | `ws-fin-42.corp.internal` | `10.0.3.42` | **Medium** | Jane Doe (Accounts Payable) | Finance analyst Windows 11 workstation |
| `ws-eng-109` | `ws-eng-109.corp.internal` | `10.0.3.109` | **Medium** | Bob Builder (DevOps Engineer) | Engineering Linux workstation |
| `srv-dev-test01` | `srv-dev-test01.corp.internal` | `10.0.99.12` | **Low** | QA Automation | Staging sandbox server |

## 5. Correlated Event Timeline
| Timestamp (UTC) | Source | Event ID | Activity Description |
|---|---|---|---|
| 2026-11-28T10:15:00Z | `LogSource.ENDPOINT` | `malware-proc-001` | Suspicious encoded PowerShell process spawned from temporary user folder on ws-eng-109 |
| 2026-11-28T10:15:00Z | `LogSource.FIREWALL` | `noise-e78048` | Normal internal HTTPS traffic allowed from 10.0.3.10 to 10.0.1.20:443 |
| 2026-11-28T10:15:10Z | `LogSource.DNS` | `c2-beacon-002` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:15:40Z | `LogSource.DNS` | `c2-beacon-003` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:16:10Z | `LogSource.DNS` | `c2-beacon-004` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:16:40Z | `LogSource.DNS` | `c2-beacon-005` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:17:10Z | `LogSource.DNS` | `c2-beacon-006` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:17:40Z | `LogSource.DNS` | `c2-beacon-007` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:18:10Z | `LogSource.DNS` | `c2-beacon-008` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:18:40Z | `LogSource.DNS` | `c2-beacon-009` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:19:00Z | `LogSource.FIREWALL` | `noise-79d7e9` | Normal internal HTTPS traffic allowed from 10.0.3.11 to 10.0.1.20:443 |
| 2026-11-28T10:19:10Z | `LogSource.DNS` | `c2-beacon-010` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:19:40Z | `LogSource.DNS` | `c2-beacon-011` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:20:10Z | `LogSource.DNS` | `c2-beacon-012` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:20:40Z | `LogSource.DNS` | `c2-beacon-013` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |

## 6. Evidence & Indicators of Compromise (IOCs)
| Indicator | Type | Context | Intel Reputation | Threat Association |
|---|---|---|---|---|
| `10.0.1.20` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.10` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.109` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.11` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.12` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.13` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.14` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.15` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.16` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.17` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.18` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.19` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.20` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.21` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `198.51.100.23` | `IPv4 Address` | Observed IP in event flow | **malicious** | Simulated-APT29-Like |
| `c2-updater.example.org` | `Domain Name` | Queried domain in DNS / Web traffic | **malicious** | Simulated-APT29-Like |
| `d41d8cd98f00b204e9800998ecf8427e0123456789abcdef0123456789abcdef` | `File Hash (SHA256)` | Process execution binary hash | **malicious** | Simulated-Stealer |

## 7. Recommended Next Steps (Analyst Review Required)
> ⚠️ **SAFETY GUARDRAIL**: The following actions are non-executable recommendations. A human security analyst must review, validate, and execute them outside this system.

| Action ID | Priority | Category | Action Title & Description | Human Approval |
|---|---|---|---|---|
| `ACT-PE-01` | `P1` | Containment | **Recommend Service Account Containment**: Revoke service token and restrict sudo privileges on production database server.<br>`Lock service account and restart database application pool.` | **Required** |
| `ACT-PE-02` | `P1` | Remediation | **Recommend Production Database Audit and Credential Rotation**: Rotate all stored database passwords and verify database integrity logs.<br>`Execute emergency database credential rotation runbook DB-ROT-004.` | **Required** |

## 8. Open Investigation Questions for SOC Analyst

- [ ] Was any data exfiltrated directly from database tables following root privilege acquisition?
- [ ] How was the web shell or initial execution established on the database server?
- [ ] Which specific system binaries or kernel exploits were leveraged?
