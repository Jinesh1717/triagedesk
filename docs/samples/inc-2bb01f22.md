# Security Incident Triage Report: Malware on srv-prod-app01.corp.internal

> 🛡️ **Simulation mode – read-only, no actions executed**
> All findings, indicators, and recommended actions were evaluated in a controlled, non-disruptive triage sandbox.

**Incident ID:** `inc-2bb01f22`  
**Generated:** 2026-11-28 06:13:10 UTC  
**Classification:** **Malware**  
**Assessed Severity:** **Critical** (`88/100 Risk Score`)  

---

## 1. Executive Summary
Identified encoded process execution spawning recurrent, low-jitter outbound DNS queries matching known Command and Control (C2) beaconing intervals.

## 2. Risk Assessment & Transparent Scoring Rationale
- **Formula:** Risk = (Category: 90 × 35%) + (Asset: 80 × 30%) + (Confidence: 94% × 20%) + (Volume: 91 × 15%) = 88/100
- **Category Weight:** 90.0/100
- **Asset Criticality Weight:** 80.0/100
- **Detection Confidence:** 94.0%
- **Signal Volume / Burst Weight:** 91.1/100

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
| 2026-11-28T10:15:00Z | `LogSource.ENDPOINT` | `malware-proc-001` | Suspicious encoded PowerShell process spawned from temporary user folder on ws-eng-109 |
| 2026-11-28T10:15:00Z | `LogSource.FIREWALL` | `noise-9b1095` | Normal internal HTTPS traffic allowed from 10.0.3.10 to 10.0.1.20:443 |
| 2026-11-28T10:15:10Z | `LogSource.DNS` | `c2-beacon-002` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:15:40Z | `LogSource.DNS` | `c2-beacon-003` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:16:10Z | `LogSource.DNS` | `c2-beacon-004` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:16:40Z | `LogSource.DNS` | `c2-beacon-005` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:17:10Z | `LogSource.DNS` | `c2-beacon-006` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:17:40Z | `LogSource.DNS` | `c2-beacon-007` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:18:10Z | `LogSource.DNS` | `c2-beacon-008` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:18:40Z | `LogSource.DNS` | `c2-beacon-009` | Periodic regular beaconing DNS query to c2-updater.example.org (198.51.100.23) from process powershell.exe |
| 2026-11-28T10:19:00Z | `LogSource.FIREWALL` | `noise-094313` | Normal internal HTTPS traffic allowed from 10.0.3.11 to 10.0.1.20:443 |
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
| `ACT-MAL-01` | `P1` | Containment | **Recommend Host Network Isolation**: Isolate the compromised host at the EDR layer while maintaining SOC analyst management tunnel.<br>`Request EDR isolation command for host (requires Tier-2 SOC authorization).` | **Required** |
| `ACT-MAL-02` | `P2` | Investigation | **Recommend Memory Dump and Process Termination**: Capture volatile RAM image for forensics prior to terminating suspicious PowerShell PID.<br>`Execute live forensic memory dump via winpmem / EDR script.` | **Required** |

## 8. Open Investigation Questions for SOC Analyst

- [ ] What was the initial delivery vector of the malicious PowerShell script?
- [ ] Are there persistence mechanisms established in registry run keys or scheduled tasks?
- [ ] Has the beacon communicated with any secondary fallback C2 IP addresses?
