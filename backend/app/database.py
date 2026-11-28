import sqlite3
import json
import os
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from app.config import settings

def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(settings.database_url)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS runs (
        run_id TEXT PRIMARY KEY,
        incident_id TEXT NOT NULL,
        current_state TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        steps_json TEXT,
        logs_count INTEGER DEFAULT 0,
        is_degraded INTEGER DEFAULT 0,
        error_message TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidents (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        status TEXT NOT NULL,
        threat_category TEXT,
        severity TEXT,
        risk_score INTEGER DEFAULT 0,
        confidence REAL DEFAULT 0.0,
        reasoning TEXT,
        affected_assets_json TEXT,
        alert_ids_json TEXT,
        report_json TEXT,
        score_breakdown_json TEXT,
        mitre_techniques_json TEXT,
        analyst_review_json TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        source TEXT NOT NULL,
        raw_payload TEXT NOT NULL,
        format TEXT NOT NULL,
        normalised_json TEXT,
        incident_id TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tool_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        run_id TEXT NOT NULL,
        agent TEXT NOT NULL,
        tool TEXT NOT NULL,
        input_payload TEXT NOT NULL,
        output_summary TEXT NOT NULL,
        duration_ms REAL NOT NULL,
        status TEXT NOT NULL,
        error_message TEXT
    )
    """)

    conn.commit()
    conn.close()

def log_tool_call(
    run_id: str,
    agent: str,
    tool: str,
    input_payload: Dict[str, Any],
    output_summary: Dict[str, Any],
    duration_ms: float,
    status: str = "success",
    error_message: Optional[str] = None
) -> int:
    timestamp = datetime.now(timezone.utc).isoformat()
    
    # Redact sensitive fields if any
    safe_input = {k: ("***" if "password" in k.lower() or "secret" in k.lower() else v) for k, v in input_payload.items()}
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO tool_logs (timestamp, run_id, agent, tool, input_payload, output_summary, duration_ms, status, error_message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        timestamp,
        run_id,
        agent,
        tool,
        json.dumps(safe_input),
        json.dumps(output_summary),
        duration_ms,
        status,
        error_message
    ))
    log_id = cursor.lastrowid
    
    # Increment logs_count on run if exists
    cursor.execute("UPDATE runs SET logs_count = logs_count + 1 WHERE run_id = ?", (run_id,))
    conn.commit()
    conn.close()

    # Also append to logs/tool_calls.jsonl
    log_record = {
        "id": log_id,
        "timestamp": timestamp,
        "run_id": run_id,
        "agent": agent,
        "tool": tool,
        "input": safe_input,
        "output": output_summary,
        "duration_ms": duration_ms,
        "status": status,
        "error": error_message
    }
    try:
        with open(settings.tool_log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_record) + "\n")
    except Exception:
        pass

    return log_id
