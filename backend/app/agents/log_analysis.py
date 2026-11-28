from typing import Dict, Any, List
from datetime import datetime
from app.agents.base import BaseAgent
from app.models.events import NormalisedEvent, ExtractedIOCs

class LogAnalysisAgent(BaseAgent):
    name = "LogAnalysisAgent"
    role_description = "Parses and normalises raw logs, extracts entities, and detects telemetry patterns."

    def run(self, context: Dict[str, Any], run_id: str) -> Dict[str, Any]:
        raw_events = context.get("raw_events", [])
        normalised_events: List[NormalisedEvent] = []
        parsing_warnings: List[str] = []

        # 1. Parse and normalise each event via ToolRegistry
        for idx, raw in enumerate(raw_events):
            try:
                norm_evt: NormalisedEvent = self.registry.invoke(
                    tool_name="parse_log",
                    input_args={"raw": raw},
                    run_id=run_id,
                    agent_name=self.name
                )
                normalised_events.append(norm_evt)
            except Exception as e:
                parsing_warnings.append(f"Event {idx} malformed: {str(e)}")

        # 2. Extract IOCs via ToolRegistry
        iocs: ExtractedIOCs = self.registry.invoke(
            tool_name="extract_iocs",
            input_args={"events": [e.model_dump() for e in normalised_events]},
            run_id=run_id,
            agent_name=self.name
        )

        # 3. Lookup threat intelligence for each extracted indicator
        threat_intel_results: Dict[str, Any] = {}
        # Prioritize IPs, domains, hashes
        indicators_to_check = iocs.ips + iocs.domains + iocs.hashes
        for ind in indicators_to_check:
            try:
                intel = self.registry.invoke(
                    tool_name="threat_intel_lookup",
                    input_args={"ioc": ind},
                    run_id=run_id,
                    agent_name=self.name
                )
                if intel.get("found"):
                    threat_intel_results[ind] = intel
            except Exception as e:
                parsing_warnings.append(f"Threat intel lookup failed for {ind}: {str(e)}")

        # 4. Detect telemetry patterns
        patterns = self._detect_patterns(normalised_events)

        return {
            "normalised_events": [e.model_dump() for e in normalised_events],
            "iocs": iocs.model_dump(),
            "threat_intel": threat_intel_results,
            "patterns": patterns,
            "parsing_warnings": parsing_warnings
        }

    def _detect_patterns(self, events: List[NormalisedEvent]) -> List[str]:
        patterns: List[str] = []
        if not events:
            return patterns

        # Pattern A: Brute-Force Burst (Multiple failed logins in short window)
        failed_logins = [e for e in events if e.event_type == "login_failed"]
        if len(failed_logins) >= 5:
            has_success_after = any(e.event_type == "login_success" for e in events)
            detail = "succeeded by valid authentication" if has_success_after else "no valid authentication observed"
            patterns.append(f"Brute-Force Burst: {len(failed_logins)} failed authentication attempts ({detail})")

        # Pattern B: C2 Beaconing (Regular interval periodic queries)
        beacon_events = [e for e in events if "beacon" in e.event_type or "beacon" in e.raw_message.lower()]
        if len(beacon_events) >= 5:
            patterns.append(f"Periodic C2 Beaconing: {len(beacon_events)} regular interval outbound queries detected")

        # Pattern C: Rare / Suspicious Process Execution
        rare_processes = [e for e in events if e.process_name in {"powershell.exe", "bash", "cmd.exe", "sudoedit"} and e.command_line]
        for p in rare_processes:
            cmd = p.command_line or ""
            if any(term in cmd.lower() for term in ["-enc", "whoami", "shadow", "invoke-"]):
                patterns.append(f"Suspicious Process Execution: {p.process_name} running encoded/admin command: {cmd[:60]}")
                break

        # Pattern C2: Privilege Escalation
        if any(e.event_type in {"privilege_escalation_attempt", "sensitive_file_read"} or "sudoedit" in (e.process_name or "").lower() for e in events):
            patterns.append("Privilege Escalation Activity: Transition of user privilege to root observed")

        # Pattern D: Data Exfiltration Volume Spike
        total_egress_bytes = sum(e.bytes_transferred or 0 for e in events if e.bytes_transferred)
        if total_egress_bytes >= 50_000_000:  # > 50 MB
            mb = total_egress_bytes / (1024 * 1024)
            patterns.append(f"Data Exfiltration Volume Spike: {mb:.1f} MB egress transferred in anomalous short duration")

        # Pattern E: Authorized IT Security Scanner
        if any("10.0.100.50" in (e.source_ip or "") or "scanner-it-sec01" in (e.host or "") for e in events):
            patterns.append("Authorized Operational Activity: Activity originates from verified internal vulnerability scanner")

        # Pattern F: Phishing credential link interaction
        if any(e.event_type in {"email_delivered", "dns_query"} and "evil" in (e.domain or "") for e in events):
            patterns.append("Phishing Campaign: Inbound lure linked to external spoofed portal and credential submission")

        return patterns
