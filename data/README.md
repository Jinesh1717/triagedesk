# Simulated Datasets & Knowledge Bases

All data used in **TriageDesk** is 100% synthetic, authorised, and non-sensitive. No real production logs, private credentials, or live external IP addresses are used.

## 1. Synthetic IP & Domain Conventions
- **External Adversary / Threat IPs**: Strictly use IANA **RFC 5737** documentation address blocks (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`).
- **Internal Corporate Assets**: Use private **RFC 1918** `10.0.x.x` lab ranges.
- **External Domains**: Strictly use reserved `example.com`, `example.org`, and `example.net` suffixes (RFC 2606).

## 2. Knowledge-Base & Scenario Files (`backend/app/data/`)

| File | Description | Records / Scope |
|---|---|---|
| `backend/app/data/threat_intel.json` | Offline simulated threat intelligence feed for IPv4s, domains, and SHA256 hashes | 12 indicators (malicious C2, brute-force botnet, phishing portal, exfil dropzone, benign scanner, empty hash) |
| `backend/app/data/mitre_attack.json` | Local MITRE ATT&CK® taxonomy subset mapped to the 7 supported threat categories | 9 techniques (`T1110`, `T1566`, `T1059`, `T1071`, `T1068`, `T1048`, `T1046`, `T1078`, `BENIGN_T0000`) |
| `backend/app/data/assets.json` | Simulated corporate asset inventory with criticality tiers (`Critical`, `High`, `Medium`, `Low`) | 8 assets (`srv-prod-db01`, `srv-prod-auth01`, `srv-prod-app01`, `srv-file-share01`, `ws-finance-042`, `ws-eng-109`, `srv-dev-test01`, `scanner-it-sec01`) |
| `backend/app/data/scenarios.py` | Deterministic scenario generator producing 6 attack/benign scenarios + background enterprise traffic noise | 244 total events across 6 scenarios |

## 3. Scenario Breakdown

| Scenario ID | Title | Total Events (incl. Noise) | Expected Category |
|---|---|---|---|
| `scenario-1-brute-force` | SSH/RDP Brute Force with Eventual Compromise | 56 | Brute Force |
| `scenario-2-phishing` | Spearphishing Email with Credential Harvesting Portal | 22 | Phishing |
| `scenario-3-malware-c2` | Endpoint Malware Execution with C2 Beaconing Loop | 38 | Malware |
| `scenario-4-priv-esc` | Kernel / Sudo Exploitation for Local Root Privilege Escalation | 22 | Privilege Escalation |
| `scenario-5-data-exfiltration` | High-Volume Off-Hours Corporate Data Exfiltration | 42 | Data Exfiltration |
| `scenario-6-benign-scanner` | Scheduled IT Vulnerability Assessment Scan (Benign) | 64 | Benign/False Positive |

## 4. Custom Ingestion
Analysts can also upload custom `.json`, `.csv`, or `.log` files via the **Alert Queue** UI (`POST /alerts/upload`) or ingest individual JSON events via `POST /alerts/ingest`.
