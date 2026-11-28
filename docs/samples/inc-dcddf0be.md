# Security Incident Triage Report: Data Exfiltration on srv-prod-app01.corp.internal

> 🛡️ **Simulation mode – read-only, no actions executed**
> All findings, indicators, and recommended actions were evaluated in a controlled, non-disruptive triage sandbox.

**Incident ID:** `inc-dcddf0be`  
**Generated:** 2026-11-28 06:11:53 UTC  
**Classification:** **Data Exfiltration**  
**Assessed Severity:** **Critical** (`91/100 Risk Score`)  

---

## 1. Executive Summary
Detected off-hours egress data volume anomaly (3469.0 MB total transferred) to unapproved external infrastructure, exhibiting characteristic staging and bulk exfiltration behavior.

## 2. Risk Assessment & Transparent Scoring Rationale
- **Formula:** Risk = (Category: 95 × 35%) + (Asset: 80 × 30%) + (Confidence: 95% × 20%) + (Volume: 100 × 15%) = 91/100
- **Category Weight:** 95.0/100
- **Asset Criticality Weight:** 80.0/100
- **Detection Confidence:** 95.0%
- **Signal Volume / Burst Weight:** 100.0/100

## 3. MITRE ATT&CK Mapping
| Technique ID | Technique Name | Tactic | Description |
|---|---|---|---|
| `T1048` | Exfiltration Over Alternative Protocol | Exfiltration | Adversaries may steal data by exfiltrating it over an alternative network protocol or unencrypted channel. |

## 4. Affected Asset Inventory
| Asset ID | Hostname | IP Address | Criticality | Owner | Role |
|---|---|---|---|---|---|
| `srv-prod-app01` | `srv-prod-app01.corp.internal` | `10.0.1.20` | **High** | Core Web Services | Public-facing API and customer checkout service |
| `srv-file-share01` | `srv-file-share01.corp.internal` | `10.0.2.5` | **High** | Enterprise Infrastructure | Corporate SMB file share and document repository |
| `ws-finance-042` | `ws-fin-42.corp.internal` | `10.0.3.42` | **Medium** | Jane Doe (Accounts Payable) | Finance analyst Windows 11 workstation |
| `ws-eng-109` | `ws-eng-109.corp.internal` | `10.0.3.109` | **Medium** | Bob Builder (DevOps Engineer) | Engineering Linux workstation |
| `srv-dev-test01` | `srv-dev-test01.corp.internal` | `10.0.99.12` | **Low** | QA Automation | Staging sandbox server |

## 5. Correlated Event Timeline
| Timestamp (UTC) | Source | Event ID | Activity Description |
|---|---|---|---|
| 2026-11-28T03:10:00Z | `LogSource.FIREWALL` | `exfil-flow-001` | Large anomalous outbound egress transfer of 85MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:10:00Z | `LogSource.FIREWALL` | `noise-d42def` | Normal internal HTTPS traffic allowed from 10.0.3.10 to 10.0.1.20:443 |
| 2026-11-28T03:10:15Z | `LogSource.FIREWALL` | `exfil-flow-002` | Large anomalous outbound egress transfer of 87MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:10:30Z | `LogSource.FIREWALL` | `exfil-flow-003` | Large anomalous outbound egress transfer of 90MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:10:45Z | `LogSource.FIREWALL` | `exfil-flow-004` | Large anomalous outbound egress transfer of 92MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:11:00Z | `LogSource.FIREWALL` | `exfil-flow-005` | Large anomalous outbound egress transfer of 95MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:11:15Z | `LogSource.FIREWALL` | `exfil-flow-006` | Large anomalous outbound egress transfer of 97MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:11:30Z | `LogSource.FIREWALL` | `exfil-flow-007` | Large anomalous outbound egress transfer of 100MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:11:45Z | `LogSource.FIREWALL` | `exfil-flow-008` | Large anomalous outbound egress transfer of 102MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:12:00Z | `LogSource.FIREWALL` | `exfil-flow-009` | Large anomalous outbound egress transfer of 105MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:12:15Z | `LogSource.FIREWALL` | `exfil-flow-010` | Large anomalous outbound egress transfer of 107MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:12:30Z | `LogSource.FIREWALL` | `exfil-flow-011` | Large anomalous outbound egress transfer of 110MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:12:45Z | `LogSource.FIREWALL` | `exfil-flow-012` | Large anomalous outbound egress transfer of 112MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:13:00Z | `LogSource.FIREWALL` | `exfil-flow-013` | Large anomalous outbound egress transfer of 115MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |
| 2026-11-28T03:13:15Z | `LogSource.FIREWALL` | `exfil-flow-014` | Large anomalous outbound egress transfer of 117MB to dropzone-exfil.example.net (203.0.113.45) outside business hours |

## 6. Evidence & Indicators of Compromise (IOCs)
| Indicator | Type | Context | Intel Reputation | Threat Association |
|---|---|---|---|---|
| `10.0.1.20` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
| `10.0.2.5` | `IPv4 Address` | Observed IP in event flow | **unknown** | Unattributed |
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
| `203.0.113.45` | `IPv4 Address` | Observed IP in event flow | **malicious** | Simulated-Data-Drop-Host |
| `dropzone-exfil.example.net` | `Domain Name` | Queried domain in DNS / Web traffic | **malicious** | Simulated-Data-Drop-Host |

## 7. Recommended Next Steps (Analyst Review Required)
> ⚠️ **SAFETY GUARDRAIL**: The following actions are non-executable recommendations. A human security analyst must review, validate, and execute them outside this system.

| Action ID | Priority | Category | Action Title & Description | Human Approval |
|---|---|---|---|---|
| `ACT-EX-01` | `P1` | Containment | **Recommend Outbound Network Connection Severing**: Terminate active TCP sessions to the external dropzone IP on corporate firewall.<br>`Execute emergency egress session cut for destination dropzone IP.` | **Required** |
| `ACT-EX-02` | `P2` | Investigation | **Recommend Forensic File-Access Audit**: Inspect file share access logs to determine exact list of confidential files staged or read.<br>`Query SMB file audit log for user session around exfiltration window.` | **Required** |

## 8. Open Investigation Questions for SOC Analyst

- [ ] What classification of intellectual property or customer data was contained in the transferred archives?
- [ ] Are there encrypted staging archives remaining on the file server local storage?
- [ ] Was the external destination IP linked to known ransomware or data broker infrastructure?
