# Security Incident Triage Report: Malware on srv-prod-app01.corp.internal

> 🛡️ **Simulation mode – read-only, no actions executed**
> All findings, indicators, and recommended actions were evaluated in a controlled, non-disruptive triage sandbox.

**Incident ID:** `inc-d380e1b8`  
**Generated:** 2026-11-28 06:11:40 UTC  
**Classification:** **Malware**  
**Assessed Severity:** **Critical** (`86/100 Risk Score`)  

---

## 1. Executive Summary
Identified encoded process execution spawning recurrent, low-jitter outbound DNS queries matching known Command and Control (C2) beaconing intervals.

## 2. Risk Assessment & Transparent Scoring Rationale
- **Formula:** Risk = (Category: 90 × 35%) + (Asset: 80 × 30%) + (Confidence: 94% × 20%) + (Volume: 80 × 15%) = 86/100
- **Category Weight:** 90.0/100
- **Asset Criticality Weight:** 80.0/100
- **Detection Confidence:** 94.0%
- **Signal Volume / Burst Weight:** 80.4/100

## 3. MITRE ATT&CK Mapping
| Technique ID | Technique Name | Tactic | Description |
|---|---|---|---|
| `T1059` | Command and Scripting Interpreter | Execution | Adversaries may abuse command and script interpreters to execute commands, scripts, or binaries. |
| `T1071` | Application Layer Protocol | Command and Control | Adversaries may communicate using application layer protocols to avoid detection/network filtering by blending in with existing traffic. |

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
| 2026-11-28T09:30:00Z | `LogSource.GENERIC` | `phish-email-001` | Inbound email subject &#x27;Urgent: Pending Invoice Verification&#x27; delivered to jane.doe@corp.internal containing URL https://evil-phish-portal.example.com/login |
| 2026-11-28T09:30:00Z | `LogSource.FIREWALL` | `noise-da6470` | Normal internal HTTPS traffic allowed from 10.0.3.10 to 10.0.1.20:443 |
| 2026-11-28T09:34:00Z | `LogSource.FIREWALL` | `noise-692310` | Normal internal HTTPS traffic allowed from 10.0.3.11 to 10.0.1.20:443 |
| 2026-11-28T09:34:12Z | `LogSource.DNS` | `phish-dns-002` | Standard query A evil-phish-portal.example.com resolved to 198.51.100.23 |
| 2026-11-28T09:34:15Z | `LogSource.WEB_WAF` | `phish-web-003` | POST https://evil-phish-portal.example.com/api/credentials HTTP/1.1 submitted credentials from 10.0.3.42 |
| 2026-11-28T09:34:25Z | `LogSource.WEB_WAF` | `phish-web-004` | POST https://evil-phish-portal.example.com/api/credentials HTTP/1.1 submitted credentials from 10.0.3.42 |
| 2026-11-28T09:34:35Z | `LogSource.WEB_WAF` | `phish-web-005` | POST https://evil-phish-portal.example.com/api/credentials HTTP/1.1 submitted credentials from 10.0.3.42 |
| 2026-11-28T09:34:45Z | `LogSource.WEB_WAF` | `phish-web-006` | POST https://evil-phish-portal.example.com/api/credentials HTTP/1.1 submitted credentials from 10.0.3.42 |
| 2026-11-28T09:34:55Z | `LogSource.WEB_WAF` | `phish-web-007` | POST https://evil-phish-portal.example.com/api/credentials HTTP/1.1 submitted credentials from 10.0.3.42 |
| 2026-11-28T09:38:00Z | `LogSource.FIREWALL` | `noise-af45c1` | Normal internal HTTPS traffic allowed from 10.0.3.12 to 10.0.1.20:443 |
| 2026-11-28T09:42:00Z | `LogSource.FIREWALL` | `noise-acd155` | Normal internal HTTPS traffic allowed from 10.0.3.13 to 10.0.1.20:443 |
| 2026-11-28T09:46:00Z | `LogSource.FIREWALL` | `noise-febbac` | Normal internal HTTPS traffic allowed from 10.0.3.14 to 10.0.1.20:443 |
| 2026-11-28T09:50:00Z | `LogSource.FIREWALL` | `noise-65c659` | Normal internal HTTPS traffic allowed from 10.0.3.15 to 10.0.1.20:443 |
| 2026-11-28T09:54:00Z | `LogSource.FIREWALL` | `noise-256831` | Normal internal HTTPS traffic allowed from 10.0.3.16 to 10.0.1.20:443 |
| 2026-11-28T09:58:00Z | `LogSource.FIREWALL` | `noise-d99047` | Normal internal HTTPS traffic allowed from 10.0.3.17 to 10.0.1.20:443 |

## 6. Evidence & Indicators of Compromise (IOCs)
| Indicator | Type | Context | Intel Reputation | Threat Association |
|---|---|---|---|---|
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
| `10.0.3.20` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.21` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.22` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.23` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.24` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.3.42` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `198.51.100.23` | `IPv4 Address` | Observed IP in event flow | **malicious** | Simulated-APT29-Like |
| `198.51.100.5` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `corp.internal` | `Domain Name` | Queried domain in DNS / Web traffic | **unknown** | Unattributed |
| `evil-phish-portal.example.com` | `Domain Name` | Queried domain in DNS / Web traffic | **malicious** | Simulated-FinPhish |

## 7. Recommended Next Steps (Analyst Review Required)
> ⚠️ **SAFETY GUARDRAIL**: The following actions are non-executable recommendations. A human security analyst must review, validate, and execute them outside this system.

| Action ID | Priority | Category | Action Title & Description | Human Approval |
|---|---|---|---|---|
| `ACT-MAL-01` | `P1` | Containment | **Recommend Host Network Isolation**: Isolate the compromised host at the EDR layer while maintaining SOC analyst management tunnel.<br>`Request EDR isolation command for host (requires Tier-2 SOC authorization).` | **Required** |
| `ACT-MAL-02` | `P2` | Investigation | **Recommend Memory Dump and Process Termination**: Capture volatile RAM image for forensics prior to terminating suspicious PowerShell PID.<br>`Execute live forensic memory dump via winpmem / EDR script.` | **Required** |

## 8. Open Investigation Questions for SOC Analyst

- [ ] What was the initial delivery vector of the malicious PowerShell script?
- [ ] Are there persistence mechanisms established in registry run keys or scheduled tasks?
- [ ] Has the beacon communicated with any secondary fallback C2 IP addresses?
