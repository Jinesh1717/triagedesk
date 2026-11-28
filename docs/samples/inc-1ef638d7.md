# Security Incident Triage Report: Benign/False Positive on srv-prod-app01.corp.internal

> 🛡️ **Simulation mode – read-only, no actions executed**
> All findings, indicators, and recommended actions were evaluated in a controlled, non-disruptive triage sandbox.

**Incident ID:** `inc-1ef638d7`  
**Generated:** 2026-11-28 06:11:54 UTC  
**Classification:** **Benign/False Positive**  
**Assessed Severity:** **Info** (`4/100 Risk Score`)  

---

## 1. Executive Summary
Observed port scan activity originates from known authorized internal security scanner appliance (scanner-it-sec01 / 10.0.100.50). Validated as authorized compliance routine.

## 2. Risk Assessment & Transparent Scoring Rationale
- **Formula:** Benign/False Positive activity verified. Score heavily dampened: Base (5) -> Final (4).
- **Category Weight:** 5.0/100
- **Asset Criticality Weight:** 80.0/100
- **Detection Confidence:** 99.0%
- **Signal Volume / Burst Weight:** 100.0/100

## 3. MITRE ATT&CK Mapping
| Technique ID | Technique Name | Tactic | Description |
|---|---|---|---|
| `N/A` | Authorized Operational Activity | Legitimate Administration | Internal authorized IT or security testing activities with known administrative origin and approval. |

## 4. Affected Asset Inventory
| Asset ID | Hostname | IP Address | Criticality | Owner | Role |
|---|---|---|---|---|---|
| `srv-prod-app01` | `srv-prod-app01.corp.internal` | `10.0.1.20` | **High** | Core Web Services | Public-facing API and customer checkout service |
| `ws-finance-042` | `ws-fin-42.corp.internal` | `10.0.3.42` | **Medium** | Jane Doe (Accounts Payable) | Finance analyst Windows 11 workstation |
| `ws-eng-109` | `ws-eng-109.corp.internal` | `10.0.3.109` | **Medium** | Bob Builder (DevOps Engineer) | Engineering Linux workstation |
| `srv-dev-test01` | `srv-dev-test01.corp.internal` | `10.0.99.12` | **Low** | QA Automation | Staging sandbox server |
| `scanner-it-sec01` | `scanner-sec01.corp.internal` | `10.0.100.50` | **Low** | Security Operations | Authorized internal vulnerability scanner appliance |

## 5. Correlated Event Timeline
| Timestamp (UTC) | Source | Event ID | Activity Description |
|---|---|---|---|
| 2026-11-28T11:00:00Z | `LogSource.FIREWALL` | `scan-probe-001` | SYN scan probe port 21 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:00Z | `LogSource.FIREWALL` | `noise-db47c6` | Normal internal HTTPS traffic allowed from 10.0.3.10 to 10.0.1.20:443 |
| 2026-11-28T11:00:02Z | `LogSource.FIREWALL` | `scan-probe-002` | SYN scan probe port 22 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:04Z | `LogSource.FIREWALL` | `scan-probe-003` | SYN scan probe port 23 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:06Z | `LogSource.FIREWALL` | `scan-probe-004` | SYN scan probe port 25 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:08Z | `LogSource.FIREWALL` | `scan-probe-005` | SYN scan probe port 80 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:10Z | `LogSource.FIREWALL` | `scan-probe-006` | SYN scan probe port 110 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:12Z | `LogSource.FIREWALL` | `scan-probe-007` | SYN scan probe port 143 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:14Z | `LogSource.FIREWALL` | `scan-probe-008` | SYN scan probe port 443 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:16Z | `LogSource.FIREWALL` | `scan-probe-009` | SYN scan probe port 445 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:18Z | `LogSource.FIREWALL` | `scan-probe-010` | SYN scan probe port 1433 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:20Z | `LogSource.FIREWALL` | `scan-probe-011` | SYN scan probe port 3306 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:22Z | `LogSource.FIREWALL` | `scan-probe-012` | SYN scan probe port 3389 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:24Z | `LogSource.FIREWALL` | `scan-probe-013` | SYN scan probe port 5432 from authorized IT security scanner 10.0.100.50 |
| 2026-11-28T11:00:26Z | `LogSource.FIREWALL` | `scan-probe-014` | SYN scan probe port 8080 from authorized IT security scanner 10.0.100.50 |

## 6. Evidence & Indicators of Compromise (IOCs)
| Indicator | Type | Context | Intel Reputation | Threat Association |
|---|---|---|---|---|
| `10.0.1.20` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.100.50` | `IPv4 Address` | Observed IP in event flow | **benign** | Internal-IT-SecOps |
| `10.0.3.10` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.11` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.12` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.13` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.14` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.15` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.16` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.17` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.18` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.19` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.99.12` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |

## 7. Recommended Next Steps (Analyst Review Required)
> ⚠️ **SAFETY GUARDRAIL**: The following actions are non-executable recommendations. A human security analyst must review, validate, and execute them outside this system.

| Action ID | Priority | Category | Action Title & Description | Human Approval |
|---|---|---|---|---|
| `ACT-BEN-01` | `P4` | Administrative | **Recommend Alert Closure and Scanner Whitelist Update**: Close alert as authorized activity and update SIEM scanner suppression rules.<br>`Mark incident as Resolved - Authorized Testing in ticket queue.` | **Required** |

## 8. Open Investigation Questions for SOC Analyst

- [ ] Does the scan schedule match the change window approved in ServiceNow Change Request?
- [ ] Were any unexpected network segments or unauthorized credentials tested by the scanner?
