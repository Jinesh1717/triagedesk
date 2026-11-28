# Security Incident Triage Report: Brute Force on srv-prod-auth01.corp.internal

> 🛡️ **Simulation mode – read-only, no actions executed**
> All findings, indicators, and recommended actions were evaluated in a controlled, non-disruptive triage sandbox.

**Incident ID:** `inc-8ae54bbb`  
**Generated:** 2026-11-28 06:13:09 UTC  
**Classification:** **Brute Force**  
**Assessed Severity:** **Critical** (`88/100 Risk Score`)  

---

## 1. Executive Summary
Observed rapid burst of authentication failures from external IP followed by an accepted login session indicating credential compromise.

## 2. Risk Assessment & Transparent Scoring Rationale
- **Formula:** Risk = (Category: 70 × 35%) + (Asset: 100 × 30%) + (Confidence: 95% × 20%) + (Volume: 100 × 15%) = 88/100
- **Category Weight:** 70.0/100
- **Asset Criticality Weight:** 100.0/100
- **Detection Confidence:** 95.0%
- **Signal Volume / Burst Weight:** 100.0/100

## 3. MITRE ATT&CK Mapping
| Technique ID | Technique Name | Tactic | Description |
|---|---|---|---|
| `T1078` | Valid Accounts | Defense Evasion | Adversaries may obtain and abuse credentials of existing accounts as a means of gaining Initial Access, Persistence, Privilege Escalation, or Defense Evasion. |
| `T1110` | Brute Force | Credential Access | Adversaries may use brute force techniques to attempt access to accounts when passwords are unknown or when password hashes are unavailable. |

## 4. Affected Asset Inventory
| Asset ID | Hostname | IP Address | Criticality | Owner | Role |
|---|---|---|---|---|---|
| `srv-prod-auth01` | `srv-prod-auth01.corp.internal` | `10.0.1.15` | **Critical** | IAM Operations | Active Directory / Kerberos Domain Controller and SSO IdP |
| `srv-prod-app01` | `srv-prod-app01.corp.internal` | `10.0.1.20` | **High** | Core Web Services | Public-facing API and customer checkout service |
| `ws-finance-042` | `ws-fin-42.corp.internal` | `10.0.3.42` | **Medium** | Jane Doe (Accounts Payable) | Finance analyst Windows 11 workstation |
| `ws-eng-109` | `ws-eng-109.corp.internal` | `10.0.3.109` | **Medium** | Bob Builder (DevOps Engineer) | Engineering Linux workstation |
| `srv-dev-test01` | `srv-dev-test01.corp.internal` | `10.0.99.12` | **Low** | QA Automation | Staging sandbox server |

## 5. Correlated Event Timeline
| Timestamp (UTC) | Source | Event ID | Activity Description |
|---|---|---|---|
| 2026-11-28T04:15:00Z | `LogSource.AUTH` | `bf-fail-001` | Failed SSH password authentication for invalid/valid user admin from 198.51.100.89 port 49152 |
| 2026-11-28T04:15:00Z | `LogSource.FIREWALL` | `noise-acda8e` | Normal internal HTTPS traffic allowed from 10.0.3.10 to 10.0.1.20:443 |
| 2026-11-28T04:15:02Z | `LogSource.AUTH` | `bf-fail-002` | Failed SSH password authentication for invalid/valid user root from 198.51.100.89 port 49153 |
| 2026-11-28T04:15:04Z | `LogSource.AUTH` | `bf-fail-003` | Failed SSH password authentication for invalid/valid user administrator from 198.51.100.89 port 49154 |
| 2026-11-28T04:15:06Z | `LogSource.AUTH` | `bf-fail-004` | Failed SSH password authentication for invalid/valid user guest from 198.51.100.89 port 49155 |
| 2026-11-28T04:15:08Z | `LogSource.AUTH` | `bf-fail-005` | Failed SSH password authentication for invalid/valid user service_account from 198.51.100.89 port 49156 |
| 2026-11-28T04:15:10Z | `LogSource.AUTH` | `bf-fail-006` | Failed SSH password authentication for invalid/valid user svc_auth from 198.51.100.89 port 49157 |
| 2026-11-28T04:15:12Z | `LogSource.AUTH` | `bf-fail-007` | Failed SSH password authentication for invalid/valid user admin from 198.51.100.89 port 49158 |
| 2026-11-28T04:15:14Z | `LogSource.AUTH` | `bf-fail-008` | Failed SSH password authentication for invalid/valid user root from 198.51.100.89 port 49159 |
| 2026-11-28T04:15:16Z | `LogSource.AUTH` | `bf-fail-009` | Failed SSH password authentication for invalid/valid user administrator from 198.51.100.89 port 49160 |
| 2026-11-28T04:15:18Z | `LogSource.AUTH` | `bf-fail-010` | Failed SSH password authentication for invalid/valid user guest from 198.51.100.89 port 49161 |
| 2026-11-28T04:15:20Z | `LogSource.AUTH` | `bf-fail-011` | Failed SSH password authentication for invalid/valid user service_account from 198.51.100.89 port 49162 |
| 2026-11-28T04:15:22Z | `LogSource.AUTH` | `bf-fail-012` | Failed SSH password authentication for invalid/valid user svc_auth from 198.51.100.89 port 49163 |
| 2026-11-28T04:15:24Z | `LogSource.AUTH` | `bf-fail-013` | Failed SSH password authentication for invalid/valid user admin from 198.51.100.89 port 49164 |
| 2026-11-28T04:15:26Z | `LogSource.AUTH` | `bf-fail-014` | Failed SSH password authentication for invalid/valid user root from 198.51.100.89 port 49165 |

## 6. Evidence & Indicators of Compromise (IOCs)
| Indicator | Type | Context | Intel Reputation | Threat Association |
|---|---|---|---|---|
| `10.0.1.15` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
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
| `198.51.100.89` | `IPv4 Address` | Observed IP in event flow | **malicious** | Simulated-Brute-Botnet |

## 7. Recommended Next Steps (Analyst Review Required)
> ⚠️ **SAFETY GUARDRAIL**: The following actions are non-executable recommendations. A human security analyst must review, validate, and execute them outside this system.

| Action ID | Priority | Category | Action Title & Description | Human Approval |
|---|---|---|---|---|
| `ACT-BF-01` | `P1` | Containment | **Recommend Targeted Account Password Reset**: Rotate passwords and invalidate active sessions for targeted accounts (e.g. administrator).<br>`Revoke-AzureADUserAllRefreshToken -ObjectId <TargetUser> (Pending Approval)` | **Required** |
| `ACT-BF-02` | `P2` | Containment | **Recommend Edge Perimeter IP Blocklist Review**: Propose edge firewall rule to block adversary source IP at ingress boundary.<br>`Submit ServiceNow change ticket to block source IP on edge firewall.` | **Required** |

## 8. Open Investigation Questions for SOC Analyst

- [ ] Were any Multi-Factor Authentication (MFA) prompts approved during the successful login?
- [ ] Did the adversary originate from an expected corporate VPN or anomalous geolocation?
- [ ] What lateral movement or post-login commands were executed immediately following authentication?
