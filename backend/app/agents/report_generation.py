from datetime import datetime, timezone
from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.llm import get_llm_provider
from app.models.incident import (
    IncidentTimelineItem, EvidenceItem, RecommendedAction,
    TriageReport, Incident, ThreatCategory, Severity, ScoreBreakdown
)

class ReportGenerationAgent(BaseAgent):
    name = "ReportGenerationAgent"
    role_description = "Drafts comprehensive, structured security incident reports with human-in-the-loop approval workflows."

    def __init__(self):
        super().__init__()
        self.llm = get_llm_provider()

    def run(self, context: Dict[str, Any], run_id: str) -> Dict[str, Any]:
        incident_id = context.get("incident_id", f"inc-{run_id[:8]}")
        category = context.get("threat_category", "Malware")
        severity_str = context.get("severity", "High")
        risk_score = context.get("risk_score", 75)
        score_breakdown = context.get("score_breakdown", {})
        mitre_techniques = context.get("mitre_techniques", [])
        affected_assets = context.get("affected_assets", [])
        events = context.get("normalised_events", [])
        iocs = context.get("iocs", {})
        threat_intel = context.get("threat_intel", {})
        reasoning = context.get("reasoning", "")
        degraded_notes = context.get("degraded_notes")

        # 1. Synthesize timeline
        timeline: List[Dict[str, Any]] = []
        for e in sorted(events, key=lambda x: x.get("timestamp", ""))[:15]:
            src_val = e.get("source_type", "generic")
            if hasattr(src_val, "value"):
                src_val = src_val.value
            elif str(src_val).startswith("LogSource."):
                src_val = str(src_val).split(".")[1].lower()

            timeline.append({
                "timestamp": e.get("timestamp", ""),
                "event_id": e.get("id", ""),
                "description": e.get("raw_message") or f"{e.get('event_type')} on {e.get('host')}",
                "severity": severity_str,
                "source": src_val
            })

        # 2. Synthesize evidence items
        evidence: List[Dict[str, Any]] = []
        for ip in iocs.get("ips", []):
            intel = threat_intel.get(ip, {})
            evidence.append({
                "ioc_type": "IPv4 Address",
                "value": ip,
                "context": "Observed IP in event flow",
                "reputation": intel.get("reputation", "unknown"),
                "threat_details": intel if intel.get("found") else None
            })
        for domain in iocs.get("domains", []):
            intel = threat_intel.get(domain, {})
            evidence.append({
                "ioc_type": "Domain Name",
                "value": domain,
                "context": "Queried domain in DNS / Web traffic",
                "reputation": intel.get("reputation", "unknown"),
                "threat_details": intel if intel.get("found") else None
            })
        for h in iocs.get("hashes", []):
            intel = threat_intel.get(h, {})
            evidence.append({
                "ioc_type": "File Hash (SHA256)",
                "value": h,
                "context": "Process execution binary hash",
                "reputation": intel.get("reputation", "unknown"),
                "threat_details": intel if intel.get("found") else None
            })

        # 3. Enrich report recommendations and open questions via LLM / Rule engine
        enrichment = self.llm.enrich_report(
            category=category,
            events=events,
            affected_assets=affected_assets,
            evidence=evidence
        )
        recommended_actions = enrichment.get("recommended_actions", [])
        open_questions = enrichment.get("open_questions", [])

        # 4. Invoke GenerateReportTool via ToolRegistry
        title = f"{category} on {affected_assets[0].get('hostname', 'Internal Network') if affected_assets else 'Target Asset'}"
        report_output = self.registry.invoke(
            tool_name="generate_report",
            input_args={
                "incident_id": incident_id,
                "title": title,
                "category": category,
                "severity": severity_str,
                "risk_score": risk_score,
                "score_breakdown": score_breakdown,
                "mitre_techniques": mitre_techniques,
                "affected_assets": affected_assets,
                "timeline": timeline,
                "evidence": evidence,
                "recommended_actions": recommended_actions,
                "open_questions": open_questions,
                "reasoning": reasoning,
                "degraded_notes": degraded_notes
            },
            run_id=run_id,
            agent_name=self.name
        )

        now_str = datetime.now(timezone.utc).isoformat()

        # Ensure score_breakdown is a validated ScoreBreakdown model
        if isinstance(score_breakdown, dict):
            sb = ScoreBreakdown(
                category_score=float(score_breakdown.get("category_score", 50.0)),
                asset_score=float(score_breakdown.get("asset_score", 50.0)),
                confidence_score=float(score_breakdown.get("confidence_score", 75.0)),
                volume_score=float(score_breakdown.get("volume_score", 50.0)),
                formula_explanation=str(score_breakdown.get("formula_explanation", "Weighted risk formula")),
                final_score=int(score_breakdown.get("final_score", risk_score))
            )
        else:
            sb = score_breakdown

        report = TriageReport(
            title=title,
            generated_at=now_str,
            incident_id=incident_id,
            executive_summary=reasoning,
            threat_category=ThreatCategory(category) if category in [c.value for c in ThreatCategory] else ThreatCategory.MALWARE,
            severity=Severity(severity_str) if severity_str in [s.value for s in Severity] else Severity.MEDIUM,
            risk_score=risk_score,
            score_breakdown=sb,
            mitre_techniques=mitre_techniques,
            affected_assets=affected_assets,
            timeline=timeline,
            evidence=evidence,
            pattern_findings=context.get("patterns", []),
            recommended_actions=recommended_actions,
            open_questions=open_questions,
            markdown_content=report_output["markdown"],
            degraded_execution_notes=degraded_notes
        )

        incident = Incident(
            id=incident_id,
            title=title,
            created_at=now_str,
            updated_at=now_str,
            status="AWAITING_ANALYST_REVIEW",
            threat_category=report.threat_category,
            severity=report.severity,
            risk_score=risk_score,
            confidence=float(context.get("confidence", 75.0)),
            reasoning=reasoning,
            affected_assets=[a.get("id") or a.get("hostname", "") for a in affected_assets],
            alert_ids=[e.get("id", "") for e in events],
            report=report,
            score_breakdown=report.score_breakdown,
            mitre_techniques=report.mitre_techniques
        )

        return {
            "incident": incident.model_dump(),
            "report": report.model_dump(),
            "report_markdown": report_output["markdown"],
            "report_html": report_output["html"]
        }
