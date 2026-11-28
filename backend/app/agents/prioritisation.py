import json
from typing import Dict, Any, List
from pathlib import Path
from app.agents.base import BaseAgent
from app.models.incident import ScoreBreakdown, Severity
from app.tools.score_risk import derive_severity
from app.config import DATA_DIR

class PrioritisationAgent(BaseAgent):
    name = "PrioritisationAgent"
    role_description = "Computes asset-weighted risk scores, assigns severity, and ranks the incident triage queue."

    def __init__(self):
        super().__init__()
        self._asset_db = self._load_assets()

    def _load_assets(self) -> Dict[str, Any]:
        p = DATA_DIR / "assets.json"
        if p.exists():
            with open(p, "r", encoding="utf-8") as f:
                return json.load(f).get("assets", {})
        return {}

    def run(self, context: Dict[str, Any], run_id: str) -> Dict[str, Any]:
        category = context.get("threat_category", "Malware")
        confidence = float(context.get("confidence", 75.0))
        events = context.get("normalised_events", [])
        iocs = context.get("iocs", {})

        # 1. Identify affected assets and determine highest criticality
        affected_hosts = set(iocs.get("hosts", []))
        affected_ips = set(iocs.get("ips", []))
        for e in events:
            if e.get("host"):
                affected_hosts.add(e["host"])
            if e.get("source_ip"):
                affected_ips.add(e["source_ip"])
            if e.get("destination_ip"):
                affected_ips.add(e["destination_ip"])

        matched_assets: List[Dict[str, Any]] = []
        highest_criticality = "Low"
        crit_levels = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}

        for asset_id, asset_info in self._asset_db.items():
            if asset_id in affected_hosts or asset_info.get("hostname") in affected_hosts or asset_info.get("ip") in affected_ips:
                matched_assets.append(asset_info)
                curr_crit = asset_info.get("criticality", "Low")
                if crit_levels.get(curr_crit, 1) > crit_levels.get(highest_criticality, 1):
                    highest_criticality = curr_crit

        # If no internal asset matched, default to Medium
        if not matched_assets:
            highest_criticality = "Medium"
            matched_assets.append({
                "id": "unregistered-asset",
                "hostname": list(affected_hosts)[0] if affected_hosts else "unknown-node",
                "ip": list(affected_ips)[0] if affected_ips else "0.0.0.0",
                "criticality": "Medium",
                "owner": "Unassigned",
                "description": "Unregistered network endpoint observed in alert stream"
            })

        # Check if off-hours activity (e.g. between 8 PM and 6 AM)
        is_off_hours = False
        if events:
            first_ts = events[0].get("timestamp", "")
            if "T02:" in first_ts or "T03:" in first_ts or "T04:" in first_ts or "T05:" in first_ts or "T22:" in first_ts:
                is_off_hours = True

        # 2. Compute transparent risk score via ToolRegistry
        score_breakdown: ScoreBreakdown = self.registry.invoke(
            tool_name="score_risk",
            input_args={
                "category": category,
                "asset_criticality": highest_criticality,
                "confidence": confidence,
                "event_count": len(events),
                "is_off_hours": is_off_hours
            },
            run_id=run_id,
            agent_name=self.name
        )

        final_score = score_breakdown.final_score
        severity = derive_severity(final_score, category)

        return {
            "risk_score": final_score,
            "severity": severity.value,
            "highest_criticality": highest_criticality,
            "affected_assets": matched_assets,
            "score_breakdown": score_breakdown.model_dump()
        }
