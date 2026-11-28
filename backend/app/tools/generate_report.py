import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from app.tools.base import BaseTool, ToolValidationError

class GenerateReportTool(BaseTool):
    name = "generate_report"
    description = "Generates a structured incident triage report in Markdown and print-ready HTML."

    def run(
        self,
        incident_id: str,
        title: str,
        category: str,
        severity: str,
        risk_score: int,
        score_breakdown: Dict[str, Any],
        mitre_techniques: List[Dict[str, Any]],
        affected_assets: List[Dict[str, Any]],
        timeline: List[Dict[str, Any]],
        evidence: List[Dict[str, Any]],
        recommended_actions: List[Dict[str, Any]],
        open_questions: List[str],
        reasoning: str,
        degraded_notes: Optional[str] = None
    ) -> Dict[str, str]:
        if not incident_id or not title:
            raise ToolValidationError("incident_id and title are required")

        generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        # Build Markdown content
        md_lines = [
            f"# Security Incident Triage Report: {title}",
            "",
            "> 🛡️ **Simulation mode – read-only, no actions executed**",
            "> All findings, indicators, and recommended actions were evaluated in a controlled, non-disruptive triage sandbox.",
            "",
            f"**Incident ID:** `{incident_id}`  ",
            f"**Generated:** {generated_at}  ",
            f"**Classification:** **{category}**  ",
            f"**Assessed Severity:** **{severity}** (`{risk_score}/100 Risk Score`)  ",
            "",
            "---",
            "",
            "## 1. Executive Summary",
            f"{reasoning.strip() if reasoning else 'Automated security analysis detected anomalous behavioral telemetry.'}",
            ""
        ]

        if degraded_notes:
            md_lines.extend([
                "> ⚠️ **Degraded Execution Notice**",
                f"> {degraded_notes}",
                ""
            ])

        # Risk Scoring Breakdown
        md_lines.extend([
            "## 2. Risk Assessment & Transparent Scoring Rationale",
            f"- **Formula:** {score_breakdown.get('formula_explanation', 'N/A')}",
            f"- **Category Weight:** {score_breakdown.get('category_score', 'N/A')}/100",
            f"- **Asset Criticality Weight:** {score_breakdown.get('asset_score', 'N/A')}/100",
            f"- **Detection Confidence:** {score_breakdown.get('confidence_score', 'N/A')}%",
            f"- **Signal Volume / Burst Weight:** {score_breakdown.get('volume_score', 'N/A')}/100",
            ""
        ])

        # MITRE ATT&CK Mapping
        md_lines.extend([
            "## 3. MITRE ATT&CK Mapping",
            "| Technique ID | Technique Name | Tactic | Description |",
            "|---|---|---|---|"
        ])
        for tech in mitre_techniques:
            tid = tech.get("id", "N/A")
            name = tech.get("name", "N/A")
            tactic = tech.get("tactic", "N/A")
            desc = tech.get("description", "N/A").replace("\n", " ")
            md_lines.append(f"| `{tid}` | {name} | {tactic} | {desc} |")
        md_lines.append("")

        # Affected Assets
        md_lines.extend([
            "## 4. Affected Asset Inventory",
            "| Asset ID | Hostname | IP Address | Criticality | Owner | Role |",
            "|---|---|---|---|---|---|"
        ])
        for asset in affected_assets:
            aid = asset.get("id", "N/A")
            host = asset.get("hostname", "N/A")
            ip = asset.get("ip", "N/A")
            crit = asset.get("criticality", "Medium")
            owner = asset.get("owner", "Security")
            desc = asset.get("description", "Internal Node")
            md_lines.append(f"| `{aid}` | `{host}` | `{ip}` | **{crit}** | {owner} | {desc} |")
        md_lines.append("")

        # Event Timeline
        md_lines.extend([
            "## 5. Correlated Event Timeline",
            "| Timestamp (UTC) | Source | Event ID | Activity Description |",
            "|---|---|---|---|"
        ])
        for item in timeline:
            ts = item.get("timestamp", "N/A")
            src = item.get("source", "N/A")
            eid = item.get("event_id", "N/A")
            desc = item.get("description", "N/A")
            md_lines.append(f"| {ts} | `{src}` | `{eid}` | {desc} |")
        md_lines.append("")

        # Evidence & IOCs
        md_lines.extend([
            "## 6. Evidence & Indicators of Compromise (IOCs)",
            "| Indicator | Type | Context | Intel Reputation | Threat Association |",
            "|---|---|---|---|---|"
        ])
        for ev in evidence:
            val = ev.get("value", "N/A")
            ioc_t = ev.get("ioc_type", "N/A")
            ctx = ev.get("context", "Observed in telemetry")
            rep = ev.get("reputation", "Unknown")
            td = ev.get("threat_details") or {}
            actor = td.get("threat_actor") or "Unattributed"
            md_lines.append(f"| `{val}` | `{ioc_t}` | {ctx} | **{rep}** | {actor} |")
        md_lines.append("")

        # Recommended Next Steps (Must require human approval)
        md_lines.extend([
            "## 7. Recommended Next Steps (Analyst Review Required)",
            "> ⚠️ **SAFETY GUARDRAIL**: The following actions are non-executable recommendations. A human security analyst must review, validate, and execute them outside this system.",
            "",
            "| Action ID | Priority | Category | Action Title & Description | Human Approval |",
            "|---|---|---|---|---|"
        ])
        for act in recommended_actions:
            aid = act.get("action_id", "ACT-01")
            prio = act.get("priority", "P1")
            cat_act = act.get("category", "Investigation")
            title_desc = f"**{act.get('title', '')}**: {act.get('description', '')}"
            if act.get("suggested_command_or_step"):
                title_desc += f"<br>`{act.get('suggested_command_or_step')}`"
            md_lines.append(f"| `{aid}` | `{prio}` | {cat_act} | {title_desc} | **Required** |")
        md_lines.append("")

        # Open Questions
        md_lines.extend([
            "## 8. Open Investigation Questions for SOC Analyst",
            ""
        ])
        for q in open_questions:
            md_lines.append(f"- [ ] {q}")
        md_lines.append("")

        markdown_text = "\n".join(md_lines)

        # Generate print-friendly HTML
        html_content = self._render_print_html(
            title=title,
            incident_id=incident_id,
            generated_at=generated_at,
            category=category,
            severity=severity,
            risk_score=risk_score,
            markdown_body=markdown_text
        )

        return {
            "markdown": markdown_text,
            "html": html_content
        }

    def _render_print_html(
        self,
        title: str,
        incident_id: str,
        generated_at: str,
        category: str,
        severity: str,
        risk_score: int,
        markdown_body: str
    ) -> str:
        # Convert simple markdown to clean printable HTML
        sev_color = {
            "Critical": "#B4443A",
            "High": "#C77B30",
            "Medium": "#B59A2E",
            "Low": "#4F8A6B",
            "Info": "#6B7C93"
        }.get(severity, "#1F3A5F")

        # Basic HTML template with clean styling
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Triage Report - {incident_id}</title>
<style>
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #1E293B;
    background: #FFFFFF;
    margin: 40px auto;
    max-width: 900px;
    line-height: 1.6;
  }}
  .badge {{
    display: inline-block;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 600;
  }}
  .sim-badge {{
    background: #E2E8F0;
    color: #475569;
    border: 1px solid #CBD5E1;
    margin-bottom: 20px;
  }}
  .sev-badge {{
    background: {sev_color}22;
    color: {sev_color};
    border: 1px solid {sev_color};
  }}
  h1 {{ font-size: 24px; margin-bottom: 8px; color: #1F3A5F; border-bottom: 2px solid #E2E8F0; padding-bottom: 8px; }}
  h2 {{ font-size: 18px; margin-top: 28px; margin-bottom: 12px; color: #1F3A5F; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 13px; }}
  th, td {{ border: 1px solid #CBD5E1; padding: 8px 12px; text-align: left; }}
  th {{ background: #F8FAFC; color: #334155; font-weight: 600; }}
  code {{ font-family: ui-monospace, Menlo, Monaco, monospace; font-size: 12px; background: #F1F5F9; padding: 2px 4px; border-radius: 3px; }}
  .notice {{ background: #FEF3C7; border-left: 4px solid #F59E0B; padding: 10px 16px; margin: 16px 0; font-size: 13px; }}
  @media print {{
    body {{ margin: 0; max-width: 100%; }}
    .no-print {{ display: none; }}
  }}
</style>
</head>
<body>
<div class="badge sim-badge">🛡️ Simulation mode – read-only, no actions executed</div>
<h1>Security Incident Triage Report: {title}</h1>
<p>
  <strong>Incident ID:</strong> <code>{incident_id}</code> &nbsp;|&nbsp;
  <strong>Generated:</strong> {generated_at} &nbsp;|&nbsp;
  <strong>Classification:</strong> {category} &nbsp;|&nbsp;
  <span class="badge sev-badge">{severity} ({risk_score}/100)</span>
</p>
<pre style="white-space: pre-wrap; font-family: inherit; font-size: 14px;">{markdown_body}</pre>
</body>
</html>"""
