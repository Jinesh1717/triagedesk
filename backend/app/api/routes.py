import asyncio
import json
import uuid
import csv
import io
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, UploadFile, File, Response, Body
from fastapi.responses import HTMLResponse, PlainTextResponse
from sse_starlette.sse import EventSourceResponse

from app.models.events import RawAlert
from app.models.incident import AnalystReviewStatus, AnalystReview, Incident
from app.orchestrator import orchestrator, WorkflowStateMachine
from app.api.sse import sse_event_generator
from app.database import get_db_connection
from app.config import settings, DATA_DIR
from app.data.scenarios import ALL_SCENARIOS, load_all_scenarios_events

router = APIRouter()

@router.post("/alerts/ingest")
async def ingest_alert(alert: Dict[str, Any]):
    """Ingests a single raw or structured security alert."""
    if not alert:
        raise HTTPException(status_code=400, detail="Alert payload cannot be empty.")
    
    alert_id = str(alert.get("id") or f"alt-{uuid.uuid4().hex[:8]}")
    ts = str(alert.get("timestamp") or datetime.now(timezone.utc).isoformat())
    source = str(alert.get("source") or alert.get("source_type") or "generic")
    payload = json.dumps(alert)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO alerts (id, timestamp, source, raw_payload, format)
        VALUES (?, ?, ?, ?, ?)
    """, (alert_id, ts, source, payload, "json"))
    conn.commit()
    conn.close()

    return {"status": "ingested", "alert_id": alert_id, "timestamp": ts}

@router.get("/alerts")
async def list_alerts(
    source: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100
):
    """Lists ingested raw security alerts with optional source and search filters."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM alerts WHERE 1=1"
    params: List[Any] = []
    if source and source.lower() != "all":
        query += " AND LOWER(source) = ?"
        params.append(source.lower())
    if search:
        query += " AND (LOWER(raw_payload) LIKE ? OR LOWER(id) LIKE ?)"
        like_term = f"%{search.lower()}%"
        params.extend([like_term, like_term])
    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)

    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()
    conn.close()

    alerts = []
    for r in rows:
        try:
            parsed = json.loads(r["raw_payload"])
        except Exception:
            parsed = {"message": r["raw_payload"]}
        alerts.append({
            "id": r["id"],
            "timestamp": r["timestamp"],
            "source": r["source"],
            "format": r["format"],
            "event_type": parsed.get("event_type", "unknown"),
            "host": parsed.get("host", "-"),
            "source_ip": parsed.get("source_ip", "-"),
            "user": parsed.get("user", "-"),
            "message": parsed.get("message", ""),
            "raw_payload": parsed
        })
    return alerts

@router.post("/runs")
async def start_triage_run(payload: Dict[str, Any] = Body(default={})):
    """Starts a full multi-agent triage run on provided or ingested alerts."""
    events = payload.get("events")
    scenario_id = payload.get("scenario_id")

    if scenario_id:
        gen_fn = ALL_SCENARIOS.get(scenario_id)
        if not gen_fn:
            raise HTTPException(status_code=404, detail=f"Scenario '{scenario_id}' not found.")
        sc_data = gen_fn()
        events = sc_data["events"]

    if not events:
        # Check alerts database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT raw_payload FROM alerts ORDER BY timestamp DESC LIMIT 50")
        rows = cursor.fetchall()
        conn.close()
        if rows:
            events = [json.loads(r["raw_payload"]) for r in rows]
        else:
            # Fallback to Scenario 1
            events = ALL_SCENARIOS["scenario-1-brute-force"]()["events"]

    run_id = f"run-{uuid.uuid4().hex[:8]}"
    incident_id = f"inc-{uuid.uuid4().hex[:8]}"
    async_run = bool(payload.get("async_run", False))

    if async_run:
        asyncio.create_task(
            orchestrator.execute_triage_run(
                raw_events=events,
                incident_id=incident_id,
                run_id=run_id
            )
        )
        return {
            "status": "started",
            "run": {"run_id": run_id, "incident_id": incident_id, "current_state": "RECEIVED"},
            "incident": {"id": incident_id}
        }

    # Execute orchestrator run synchronously
    result = await orchestrator.execute_triage_run(
        raw_events=events,
        incident_id=incident_id,
        run_id=run_id
    )

    return result

@router.get("/runs/{run_id}")
async def get_run_status(run_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")
    
    return {
        "run_id": row["run_id"],
        "incident_id": row["incident_id"],
        "current_state": row["current_state"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "steps": json.loads(row["steps_json"]) if row["steps_json"] else [],
        "logs_count": row["logs_count"],
        "is_degraded": bool(row["is_degraded"]),
        "error_message": row["error_message"]
    }

@router.get("/stream/{run_id}")
async def stream_run_events(run_id: str):
    """Server-Sent Events endpoint streaming live step transitions and agent tool calls."""
    return EventSourceResponse(sse_event_generator(run_id))

@router.get("/incidents")
async def list_incidents(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = 50
):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM incidents WHERE 1=1"
    params = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if severity:
        query += " AND severity = ?"
        params.append(severity)
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)

    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()
    conn.close()

    incidents = []
    for r in rows:
        incidents.append({
            "id": r["id"],
            "title": r["title"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
            "status": r["status"],
            "threat_category": r["threat_category"],
            "severity": r["severity"],
            "risk_score": r["risk_score"],
            "confidence": r["confidence"],
            "reasoning": r["reasoning"],
            "affected_assets": json.loads(r["affected_assets_json"]) if r["affected_assets_json"] else [],
            "alert_count": len(json.loads(r["alert_ids_json"])) if r["alert_ids_json"] else 0,
            "has_report": bool(r["report_json"]),
            "analyst_review": json.loads(r["analyst_review_json"]) if r["analyst_review_json"] else None
        })
    return incidents

@router.get("/incidents/{incident_id}")
async def get_incident_detail(incident_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM incidents WHERE id = ?", (incident_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found.")

    cursor.execute("SELECT * FROM runs WHERE incident_id = ? ORDER BY created_at DESC LIMIT 1", (incident_id,))
    run_row = cursor.fetchone()
    conn.close()

    run_info = None
    if run_row:
        run_info = {
            "run_id": run_row["run_id"],
            "current_state": run_row["current_state"],
            "steps": json.loads(run_row["steps_json"]) if run_row["steps_json"] else [],
            "logs_count": run_row["logs_count"],
            "is_degraded": bool(run_row["is_degraded"]),
            "error_message": run_row["error_message"]
        }

    return {
        "id": row["id"],
        "title": row["title"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "status": row["status"],
        "threat_category": row["threat_category"],
        "severity": row["severity"],
        "risk_score": row["risk_score"],
        "confidence": row["confidence"],
        "reasoning": row["reasoning"],
        "affected_assets": json.loads(row["affected_assets_json"]) if row["affected_assets_json"] else [],
        "alert_ids": json.loads(row["alert_ids_json"]) if row["alert_ids_json"] else [],
        "report": json.loads(row["report_json"]) if row["report_json"] else None,
        "score_breakdown": json.loads(row["score_breakdown_json"]) if row["score_breakdown_json"] else None,
        "mitre_techniques": json.loads(row["mitre_techniques_json"]) if row["mitre_techniques_json"] else [],
        "analyst_review": json.loads(row["analyst_review_json"]) if row["analyst_review_json"] else None,
        "run": run_info
    }

@router.post("/incidents/{incident_id}/review")
async def review_incident(incident_id: str, review_data: Dict[str, Any]):
    status_str = review_data.get("status", "").lower()
    analyst_name = review_data.get("analyst_name", "SOC Analyst")
    comments = review_data.get("comments", "Triage reviewed and decision recorded.")

    if status_str not in {"approved", "rejected"}:
        raise HTTPException(status_code=400, detail="Review status must be 'approved' or 'rejected'.")

    review_obj = AnalystReview(
        incident_id=incident_id,
        analyst_name=analyst_name,
        status=AnalystReviewStatus(status_str),
        comments=comments,
        reviewed_at=datetime.utcnow().isoformat() + "Z"
    )

    new_incident_status = "APPROVED" if status_str == "approved" else "REJECTED"

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE incidents
        SET status = ?, analyst_review_json = ?, updated_at = ?
        WHERE id = ?
    """, (
        new_incident_status,
        json.dumps(review_obj.model_dump()),
        datetime.utcnow().isoformat() + "Z",
        incident_id
    ))
    conn.commit()
    conn.close()

    return {"status": "success", "incident_id": incident_id, "review": review_obj.model_dump()}

@router.get("/incidents/{incident_id}/report")
async def get_incident_report(incident_id: str, format: str = Query("md", pattern="^(md|html)$")):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT report_json, title FROM incidents WHERE id = ?", (incident_id,))
    row = cursor.fetchone()
    conn.close()

    if not row or not row["report_json"]:
        raise HTTPException(status_code=404, detail="Report not found for incident.")

    report_data = json.loads(row["report_json"])
    md_content = report_data.get("markdown_content", "# Incident Report\nNo content available.")

    if format == "html":
        from app.tools.generate_report import GenerateReportTool
        tool = GenerateReportTool()
        html_out = tool._render_print_html(
            title=report_data.get("title", row["title"]),
            incident_id=incident_id,
            generated_at=report_data.get("generated_at", ""),
            category=report_data.get("threat_category", "Malware"),
            severity=report_data.get("severity", "Medium"),
            risk_score=report_data.get("risk_score", 50),
            markdown_body=md_content
        )
        return HTMLResponse(content=html_out)
    else:
        return PlainTextResponse(content=md_content, media_type="text/markdown")

@router.get("/logs/tools")
async def get_tool_logs(
    run_id: Optional[str] = None,
    tool: Optional[str] = None,
    agent: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100
):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM tool_logs WHERE 1=1"
    params = []
    if run_id:
        query += " AND run_id = ?"
        params.append(run_id)
    if tool:
        query += " AND tool = ?"
        params.append(tool)
    if agent:
        query += " AND agent = ?"
        params.append(agent)
    if status:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()
    conn.close()

    logs = []
    for r in rows:
        logs.append({
            "id": r["id"],
            "timestamp": r["timestamp"],
            "run_id": r["run_id"],
            "agent": r["agent"],
            "tool": r["tool"],
            "input_payload": json.loads(r["input_payload"]) if r["input_payload"] else {},
            "output_summary": json.loads(r["output_summary"]) if r["output_summary"] else {},
            "duration_ms": r["duration_ms"],
            "status": r["status"],
            "error_message": r["error_message"]
        })
    return logs

@router.post("/demo/load-scenario")
async def load_demo_scenario(data: Dict[str, Any]):
    scenario_id = data.get("scenario_id", "scenario-1-brute-force")
    auto_run = bool(data.get("auto_run", True))

    gen_fn = ALL_SCENARIOS.get(scenario_id)
    if not gen_fn:
        raise HTTPException(
            status_code=400,
            detail=f"Scenario '{scenario_id}' unknown. Available: {list(ALL_SCENARIOS.keys())}"
        )

    scenario_data = gen_fn()
    events = scenario_data["events"]

    # Ingest alerts
    conn = get_db_connection()
    cursor = conn.cursor()
    for evt in events:
        cursor.execute("""
            INSERT OR REPLACE INTO alerts (id, timestamp, source, raw_payload, format)
            VALUES (?, ?, ?, ?, ?)
        """, (
            evt["id"],
            evt["timestamp"],
            evt.get("source_type", "generic"),
            json.dumps(evt),
            "json"
        ))
    conn.commit()
    conn.close()

    run_result = None
    if auto_run:
        run_id = f"run-{uuid.uuid4().hex[:8]}"
        incident_id = f"inc-{uuid.uuid4().hex[:8]}"
        run_result = await orchestrator.execute_triage_run(
            raw_events=events,
            incident_id=incident_id,
            run_id=run_id
        )

    return {
        "status": "loaded",
        "scenario": {
            "id": scenario_data["id"],
            "name": scenario_data["name"],
            "expected_category": scenario_data["expected_category"],
            "expected_severity": scenario_data["expected_severity"],
            "events_count": len(events)
        },
        "run_result": run_result
    }

@router.post("/demo/inject-fault")
async def inject_fault_toggle(data: Dict[str, Any]):
    enabled = bool(data.get("enabled", True))
    tool_name = str(data.get("tool_name", "threat_intel_lookup"))
    failure_count = int(data.get("failure_count", 1))

    settings.fault_injection_enabled = enabled
    settings.fault_tool_name = tool_name
    settings.fault_failure_count = failure_count

    # Reset fault counter in registry
    from app.tools.registry import registry
    registry.fault_counters.clear()

    return {
        "fault_injection_enabled": settings.fault_injection_enabled,
        "fault_tool_name": settings.fault_tool_name,
        "fault_failure_count": settings.fault_failure_count,
        "message": f"Fault injection {'ENABLED' if enabled else 'DISABLED'} on '{tool_name}'."
    }

@router.get("/assets")
async def get_assets():
    p = DATA_DIR / "assets.json"
    if p.exists():
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f).get("assets", {})
    return {}

@router.post("/alerts/upload")
async def upload_custom_alerts(file: UploadFile = File(...), auto_run: bool = True):
    content = await file.read()
    filename = file.filename or "upload.json"
    events = []

    try:
        if filename.endswith(".json"):
            parsed = json.loads(content.decode("utf-8"))
            events = parsed if isinstance(parsed, list) else [parsed]
        elif filename.endswith(".csv"):
            text = content.decode("utf-8")
            reader = csv.DictReader(io.StringIO(text))
            for row in reader:
                events.append(dict(row))
        else:
            # Line by line log
            lines = content.decode("utf-8").splitlines()
            for idx, line in enumerate(lines):
                if line.strip():
                    events.append({
                        "id": f"upload-line-{idx+1}",
                        "message": line.strip(),
                        "timestamp": datetime.utcnow().isoformat() + "Z"
                    })
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse uploaded file: {str(e)}")

    if not events:
        raise HTTPException(status_code=400, detail="Uploaded file contained no valid events.")

    run_result = None
    if auto_run:
        run_id = f"run-{uuid.uuid4().hex[:8]}"
        incident_id = f"inc-{uuid.uuid4().hex[:8]}"
        run_result = await orchestrator.execute_triage_run(
            raw_events=events,
            incident_id=incident_id,
            run_id=run_id
        )

    return {
        "status": "processed",
        "file": filename,
        "events_count": len(events),
        "run_result": run_result
    }

@router.get("/stats/dashboard")
async def get_dashboard_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as cnt FROM alerts")
    alerts_count = cursor.fetchone()["cnt"]

    cursor.execute("SELECT COUNT(*) as cnt FROM incidents")
    incidents_count = cursor.fetchone()["cnt"]

    cursor.execute("SELECT COUNT(*) as cnt FROM incidents WHERE severity = 'Critical' AND status NOT IN ('APPROVED', 'REJECTED')")
    critical_open = cursor.fetchone()["cnt"]

    cursor.execute("SELECT severity, COUNT(*) as cnt FROM incidents GROUP BY severity")
    severity_breakdown = {r["severity"]: r["cnt"] for r in cursor.fetchall() if r["severity"]}

    cursor.execute("SELECT threat_category, COUNT(*) as cnt FROM incidents GROUP BY threat_category")
    category_breakdown = {r["threat_category"]: r["cnt"] for r in cursor.fetchall() if r["threat_category"]}

    cursor.execute("SELECT AVG(duration_ms) as avg_d FROM tool_logs")
    avg_duration_row = cursor.fetchone()
    avg_tool_ms = round(avg_duration_row["avg_d"] or 0.0, 1)

    # Alerts over time (grouped by HH:00 UTC)
    cursor.execute("SELECT timestamp FROM alerts ORDER BY timestamp ASC")
    alert_ts_rows = cursor.fetchall()
    time_buckets: Dict[str, int] = {}
    for r in alert_ts_rows:
        ts = str(r["timestamp"] or "")
        bucket = ts[11:13] + ":00" if len(ts) >= 13 and "T" in ts else "00:00"
        time_buckets[bucket] = time_buckets.get(bucket, 0) + 1
    alerts_over_time = [{"time": k, "alerts": v} for k, v in sorted(time_buckets.items())]

    # Top affected assets
    cursor.execute("SELECT affected_assets_json FROM incidents")
    asset_counts: Dict[str, int] = {}
    for r in cursor.fetchall():
        if r["affected_assets_json"]:
            for asset in json.loads(r["affected_assets_json"]):
                if asset:
                    asset_counts[asset] = asset_counts.get(asset, 0) + 1
    top_affected_assets = [
        {"asset": k, "incidents": v}
        for k, v in sorted(asset_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    ]

    conn.close()

    return {
        "alerts_ingested": alerts_count,
        "incidents_total": incidents_count,
        "critical_open": critical_open,
        "avg_tool_duration_ms": avg_tool_ms,
        "severity_distribution": severity_breakdown,
        "category_distribution": category_breakdown,
        "alerts_over_time": alerts_over_time,
        "top_affected_assets": top_affected_assets,
        "simulation_mode": True
    }
