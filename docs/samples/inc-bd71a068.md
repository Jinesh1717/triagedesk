# Security Incident Triage Report: Privilege Escalation on srv-prod-db01.corp.internal

> 🛡️ **Simulation mode – read-only, no actions executed**
> All findings, indicators, and recommended actions were evaluated in a controlled, non-disruptive triage sandbox.

**Incident ID:** `inc-bd71a068`  
**Generated:** 2026-11-28 06:11:53 UTC  
**Classification:** **Privilege Escalation**  
**Assessed Severity:** **Critical** (`93/100 Risk Score`)  

---

## 1. Executive Summary
Execution telemetry reveals low-privilege service account invoking local exploitation mechanisms (sudoedit/kernel exploit) and transitioning UID to root followed by credential file reads.

## 2. Risk Assessment & Transparent Scoring Rationale
- **Formula:** Risk = (Category: 85 × 35%) + (Asset: 100 × 30%) + (Confidence: 96% × 20%) + (Volume: 95 × 15%) = 93/100
- **Category Weight:** 85.0/100
- **Asset Criticality Weight:** 100.0/100
- **Detection Confidence:** 96.0%
- **Signal Volume / Burst Weight:** 95.4/100

## 3. MITRE ATT&CK Mapping
| Technique ID | Technique Name | Tactic | Description |
|---|---|---|---|
| `T1068` | Exploitation for Privilege Escalation | Privilege Escalation | Adversaries may exploit software vulnerabilities in an attempt to elevate privileges. |
| `T1078` | Valid Accounts | Defense Evasion | Adversaries may obtain and abuse credentials of existing accounts as a means of gaining Initial Access, Persistence, Privilege Escalation, or Defense Evasion. |

## 4. Affected Asset Inventory
| Asset ID | Hostname | IP Address | Criticality | Owner | Role |
|---|---|---|---|---|---|
| `srv-prod-db01` | `srv-prod-db01.corp.internal` | `10.0.1.10` | **Critical** | Data Platform Team | Primary PostgreSQL cluster hosting customer PII and financial records |
| `srv-prod-app01` | `srv-prod-app01.corp.internal` | `10.0.1.20` | **High** | Core Web Services | Public-facing API and customer checkout service |
| `ws-finance-042` | `ws-fin-42.corp.internal` | `10.0.3.42` | **Medium** | Jane Doe (Accounts Payable) | Finance analyst Windows 11 workstation |
| `ws-eng-109` | `ws-eng-109.corp.internal` | `10.0.3.109` | **Medium** | Bob Builder (DevOps Engineer) | Engineering Linux workstation |
| `srv-dev-test01` | `srv-dev-test01.corp.internal` | `10.0.99.12` | **Low** | QA Automation | Staging sandbox server |

## 5. Correlated Event Timeline
| Timestamp (UTC) | Source | Event ID | Activity Description |
|---|---|---|---|
| 2026-11-28T02:45:00Z | `LogSource.ENDPOINT` | `pe-cmd-001` | Low-privilege service account app_service running enumeration commands on production database |
| 2026-11-28T02:45:00Z | `LogSource.FIREWALL` | `noise-29145c` | Normal internal HTTPS traffic allowed from 10.0.3.10 to 10.0.1.20:443 |
| 2026-11-28T02:45:20Z | `LogSource.ENDPOINT` | `pe-exploit-002` | Exploitation of local elevation mechanism detected. UID switched from 1001 (app_service) to 0 (root) |
| 2026-11-28T02:45:35Z | `LogSource.ENDPOINT` | `pe-file-003` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:45:40Z | `LogSource.ENDPOINT` | `pe-file-004` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:45:45Z | `LogSource.ENDPOINT` | `pe-file-005` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:45:50Z | `LogSource.ENDPOINT` | `pe-file-006` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:45:55Z | `LogSource.ENDPOINT` | `pe-file-007` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:46:00Z | `LogSource.ENDPOINT` | `pe-file-008` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:46:05Z | `LogSource.ENDPOINT` | `pe-file-009` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:46:10Z | `LogSource.ENDPOINT` | `pe-file-010` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:46:15Z | `LogSource.ENDPOINT` | `pe-file-011` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:46:20Z | `LogSource.ENDPOINT` | `pe-file-012` | Root process reading database credentials and private key files on srv-prod-db01 |
| 2026-11-28T02:49:00Z | `LogSource.FIREWALL` | `noise-0041d8` | Normal internal HTTPS traffic allowed from 10.0.3.11 to 10.0.1.20:443 |
| 2026-11-28T02:53:00Z | `LogSource.FIREWALL` | `noise-356d9c` | Normal internal HTTPS traffic allowed from 10.0.3.12 to 10.0.1.20:443 |

## 6. Evidence & Indicators of Compromise (IOCs)
| Indicator | Type | Context | Intel Reputation | Threat Association |
|---|---|---|---|---|
| `10.0.1.10` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.1.20` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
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
| `a6c5f7823901bde334f59012cdbf1092a83c7491d9043210abef772390184421` | `File Hash (SHA256)` | Process execution binary hash | **malicious** | Simulated-RedTeam-Dropper |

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
