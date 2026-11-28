from typing import Dict, Any, List
from app.llm.base import LLMProvider
from app.models.incident import ThreatCategory

class RuleBasedProvider(LLMProvider):
    """Deterministic, rule-based provider that works offline with no API key."""

    def classify_threat(
        self,
        events: List[Dict[str, Any]],
        iocs: Dict[str, Any],
        patterns: List[str]
    ) -> Dict[str, Any]:
        # Analyze event types, IOC threat intel, and detected patterns
        event_types = [e.get("event_type", "") for e in events]
        raw_msgs = " ".join([e.get("raw_message", "") + " " + e.get("message", "") for e in events]).lower()
        ioc_tags = []
        for ioc_details in iocs.values():
            if isinstance(ioc_details, dict):
                ioc_tags.extend(ioc_details.get("tags", []))

        # 1. Benign Scanner Check
        if "internal_scanner" in ioc_tags or "authorized_audit" in ioc_tags or "authorized it security scanner" in raw_msgs:
            return {
                "category": ThreatCategory.BENIGN_FALSE_POSITIVE.value,
                "confidence": 99.0,
                "reasoning": (
                    "Observed port scan activity originates from known authorized internal security "
                    "scanner appliance (scanner-it-sec01 / 10.0.100.50). Validated as authorized compliance routine."
                ),
                "is_fallback": False
            }

        # 2. Phishing Check
        if any("phish" in p.lower() for p in patterns) or "email_delivered" in event_types or "phishing" in ioc_tags:
            return {
                "category": ThreatCategory.PHISHING.value,
                "confidence": 92.0,
                "reasoning": (
                    "Correlation between inbound social engineering email message, DNS query resolution "
                    "for spoofed portal domain, and subsequent HTTP credential submission."
                ),
                "is_fallback": False
            }

        # 3. Data Exfiltration Check
        if any("exfil" in p.lower() or "spike" in p.lower() for p in patterns) or "outbound_data_spike" in event_types or "exfiltration" in ioc_tags:
            total_bytes = sum(e.get("bytes_transferred", 0) for e in events)
            mb = total_bytes / (1024 * 1024)
            return {
                "category": ThreatCategory.DATA_EXFILTRATION.value,
                "confidence": 95.0,
                "reasoning": (
                    f"Detected off-hours egress data volume anomaly ({mb:.1f} MB total transferred) "
                    "to unapproved external infrastructure, exhibiting characteristic staging and bulk exfiltration behavior."
                ),
                "is_fallback": False
            }

        # 4. Privilege Escalation Check
        if any("privilege escalation" in p.lower() or "root" in p.lower() for p in patterns) or "privilege_escalation_attempt" in event_types or "sensitive_file_read" in event_types:
            return {
                "category": ThreatCategory.PRIVILEGE_ESCALATION.value,
                "confidence": 96.0,
                "reasoning": (
                    "Execution telemetry reveals low-privilege service account invoking local exploitation "
                    "mechanisms (sudoedit/kernel exploit) and transitioning UID to root followed by credential file reads."
                ),
                "is_fallback": False
            }

        # 5. Malware with C2 Beaconing Check
        if any("beacon" in p.lower() for p in patterns) or "dns_beacon" in event_types or "c2" in ioc_tags:
            return {
                "category": ThreatCategory.MALWARE.value,
                "confidence": 94.0,
                "reasoning": (
                    "Identified encoded process execution spawning recurrent, low-jitter outbound "
                    "DNS queries matching known Command and Control (C2) beaconing intervals."
                ),
                "is_fallback": False
            }

        # 6. Brute Force Check
        if any("burst" in p.lower() or "brute" in p.lower() for p in patterns) or event_types.count("login_failed") >= 3:
            has_success = "login_success" in event_types
            compromise_txt = "followed by an accepted login session indicating credential compromise." if has_success else "currently contained."
            return {
                "category": ThreatCategory.BRUTE_FORCE.value,
                "confidence": 95.0 if has_success else 88.0,
                "reasoning": (
                    f"Observed rapid burst of authentication failures from external IP {compromise_txt}"
                ),
                "is_fallback": False
            }

        # 7. Recon / Port Scan
        if "port_scan_probe" in event_types or any("scan" in p.lower() for p in patterns):
            return {
                "category": ThreatCategory.RECON_PORT_SCAN.value,
                "confidence": 85.0,
                "reasoning": "Observed multi-port sequential probe activity from single external source.",
                "is_fallback": False
            }

        # Default fallback
        return {
            "category": ThreatCategory.MALWARE.value,
            "confidence": 70.0,
            "reasoning": "Anomalous telemetry detected requiring deeper analyst verification.",
            "is_fallback": False
        }

    def enrich_report(
        self,
        category: str,
        events: List[Dict[str, Any]],
        affected_assets: List[Dict[str, Any]],
        evidence: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        actions = []
        open_questions = []

        if category == ThreatCategory.BRUTE_FORCE.value:
            actions = [
                {
                    "action_id": "ACT-BF-01",
                    "title": "Recommend Targeted Account Password Reset",
                    "description": "Rotate passwords and invalidate active sessions for targeted accounts (e.g. administrator).",
                    "category": "Containment",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Revoke-AzureADUserAllRefreshToken -ObjectId <TargetUser> (Pending Approval)",
                    "priority": "P1"
                },
                {
                    "action_id": "ACT-BF-02",
                    "title": "Recommend Edge Perimeter IP Blocklist Review",
                    "description": "Propose edge firewall rule to block adversary source IP at ingress boundary.",
                    "category": "Containment",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Submit ServiceNow change ticket to block source IP on edge firewall.",
                    "priority": "P2"
                }
            ]
            open_questions = [
                "Were any Multi-Factor Authentication (MFA) prompts approved during the successful login?",
                "Did the adversary originate from an expected corporate VPN or anomalous geolocation?",
                "What lateral movement or post-login commands were executed immediately following authentication?"
            ]

        elif category == ThreatCategory.PHISHING.value:
            actions = [
                {
                    "action_id": "ACT-PH-01",
                    "title": "Recommend Resetting Victim User Credentials",
                    "description": "Force password reset and terminate OAuth/MFA session tokens for affected employee.",
                    "category": "Containment",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Initiate urgent credential reset workflow in Okta / Entra ID.",
                    "priority": "P1"
                },
                {
                    "action_id": "ACT-PH-02",
                    "title": "Recommend Enterprise Mailbox Purge & DNS Sinkholing",
                    "description": "Search email gateway for identical subject lines and sinkhole phishing domain on internal DNS.",
                    "category": "Eradication",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Search-Mailbox -SearchQuery 'Subject:Urgent Invoice' -DeleteContent",
                    "priority": "P2"
                }
            ]
            open_questions = [
                "How many additional internal recipients received the identical email message?",
                "Did the user submit credentials or download a secondary payload?",
                "Was session token theft / adversary-in-the-middle proxying observed?"
            ]

        elif category == ThreatCategory.MALWARE.value:
            actions = [
                {
                    "action_id": "ACT-MAL-01",
                    "title": "Recommend Host Network Isolation",
                    "description": "Isolate the compromised host at the EDR layer while maintaining SOC analyst management tunnel.",
                    "category": "Containment",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Request EDR isolation command for host (requires Tier-2 SOC authorization).",
                    "priority": "P1"
                },
                {
                    "action_id": "ACT-MAL-02",
                    "title": "Recommend Memory Dump and Process Termination",
                    "description": "Capture volatile RAM image for forensics prior to terminating suspicious PowerShell PID.",
                    "category": "Investigation",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Execute live forensic memory dump via winpmem / EDR script.",
                    "priority": "P2"
                }
            ]
            open_questions = [
                "What was the initial delivery vector of the malicious PowerShell script?",
                "Are there persistence mechanisms established in registry run keys or scheduled tasks?",
                "Has the beacon communicated with any secondary fallback C2 IP addresses?"
            ]

        elif category == ThreatCategory.PRIVILEGE_ESCALATION.value:
            actions = [
                {
                    "action_id": "ACT-PE-01",
                    "title": "Recommend Service Account Containment",
                    "description": "Revoke service token and restrict sudo privileges on production database server.",
                    "category": "Containment",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Lock service account and restart database application pool.",
                    "priority": "P1"
                },
                {
                    "action_id": "ACT-PE-02",
                    "title": "Recommend Production Database Audit and Credential Rotation",
                    "description": "Rotate all stored database passwords and verify database integrity logs.",
                    "category": "Remediation",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Execute emergency database credential rotation runbook DB-ROT-004.",
                    "priority": "P1"
                }
            ]
            open_questions = [
                "Was any data exfiltrated directly from database tables following root privilege acquisition?",
                "How was the web shell or initial execution established on the database server?",
                "Which specific system binaries or kernel exploits were leveraged?"
            ]

        elif category == ThreatCategory.DATA_EXFILTRATION.value:
            actions = [
                {
                    "action_id": "ACT-EX-01",
                    "title": "Recommend Outbound Network Connection Severing",
                    "description": "Terminate active TCP sessions to the external dropzone IP on corporate firewall.",
                    "category": "Containment",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Execute emergency egress session cut for destination dropzone IP.",
                    "priority": "P1"
                },
                {
                    "action_id": "ACT-EX-02",
                    "title": "Recommend Forensic File-Access Audit",
                    "description": "Inspect file share access logs to determine exact list of confidential files staged or read.",
                    "category": "Investigation",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Query SMB file audit log for user session around exfiltration window.",
                    "priority": "P2"
                }
            ]
            open_questions = [
                "What classification of intellectual property or customer data was contained in the transferred archives?",
                "Are there encrypted staging archives remaining on the file server local storage?",
                "Was the external destination IP linked to known ransomware or data broker infrastructure?"
            ]

        elif category == ThreatCategory.BENIGN_FALSE_POSITIVE.value:
            actions = [
                {
                    "action_id": "ACT-BEN-01",
                    "title": "Recommend Alert Closure and Scanner Whitelist Update",
                    "description": "Close alert as authorized activity and update SIEM scanner suppression rules.",
                    "category": "Administrative",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Mark incident as Resolved - Authorized Testing in ticket queue.",
                    "priority": "P4"
                }
            ]
            open_questions = [
                "Does the scan schedule match the change window approved in ServiceNow Change Request?",
                "Were any unexpected network segments or unauthorized credentials tested by the scanner?"
            ]
        else:
            actions = [
                {
                    "action_id": "ACT-GEN-01",
                    "title": "Recommend Tier-2 Manual Analyst Review",
                    "description": "Assign incident to senior SOC analyst for custom triage.",
                    "category": "Investigation",
                    "requires_human_approval": True,
                    "suggested_command_or_step": "Escalate ticket to on-duty incident response team.",
                    "priority": "P2"
                }
            ]
            open_questions = ["What additional telemetry sources can be pulled to confirm adversary intent?"]

        return {
            "recommended_actions": actions,
            "open_questions": open_questions
        }
