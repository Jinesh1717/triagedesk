import asyncio
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Callable
from pathlib import Path

from app.models.workflow import WorkflowState, StepExecution, WorkflowRun
from app.models.incident import Incident, TriageReport
from app.orchestrator.state_machine import WorkflowStateMachine, StateMachineError
from app.agents.log_analysis import LogAnalysisAgent
from app.agents.threat_classification import ThreatClassificationAgent
from app.agents.prioritisation import PrioritisationAgent
from app.agents.report_generation import ReportGenerationAgent
from app.database import get_db_connection
from app.config import REPORTS_DIR

# Event broadcaster for SSE
sse_subscribers: Dict[str, List[asyncio.Queue]] = {}

def subscribe_to_run(run_id: str) -> asyncio.Queue:
    q = asyncio.Queue()
    if run_id not in sse_subscribers:
        sse_subscribers[run_id] = []
    sse_subscribers[run_id].append(q)
    return q

def unsubscribe_from_run(run_id: str, q: asyncio.Queue):
    if run_id in sse_subscribers and q in sse_subscribers[run_id]:
        sse_subscribers[run_id].remove(q)

async def broadcast_run_update(run_id: str, data: Dict[str, Any]):
    if run_id in sse_subscribers:
        for q in list(sse_subscribers[run_id]):
            try:
                await q.put(data)
            except Exception:
                pass

class OrchestratorEngine:
    def __init__(self):
        self.log_agent = LogAnalysisAgent()
        self.threat_agent = ThreatClassificationAgent()
        self.prioritisation_agent = PrioritisationAgent()
        self.report_agent = ReportGenerationAgent()

    async def execute_triage_run(
        self,
        raw_events: List[Dict[str, Any]],
        incident_id: Optional[str] = None,
        run_id: Optional[str] = None
    ) -> Dict[str, Any]:
        run_id = run_id or f"run-{uuid.uuid4().hex[:8]}"
        incident_id = incident_id or f"inc-{uuid.uuid4().hex[:8]}"
        now_str = datetime.now(timezone.utc).isoformat()

        run = WorkflowRun(
            run_id=run_id,
            incident_id=incident_id,
            current_state=WorkflowState.RECEIVED,
            created_at=now_str,
            updated_at=now_str,
            steps=[]
        )
        self._save_run(run)
        await broadcast_run_update(run_id, {"event": "run_status", "data": run.model_dump()})

        context: Dict[str, Any] = {
            "run_id": run_id,
            "incident_id": incident_id,
            "raw_events": raw_events
        }

        # Step 1: Parsing & Normalising
        await self._transition_run(run, WorkflowState.PARSING)
        step_parse = StepExecution(
            step_name="Log Ingestion & Normalisation",
            agent_name=self.log_agent.name,
            state="in_progress",
            started_at=datetime.now(timezone.utc).isoformat()
        )
        run.steps.append(step_parse)
        self._save_run(run)
        await broadcast_run_update(run_id, {"event": "step_update", "step": step_parse.model_dump()})

        # Step 2: Log Analysis & Entity Extraction
        log_res = await self._run_step_with_retry(
            step=step_parse,
            fn=lambda: self.log_agent.run(context, run_id=run_id),
            run=run
        )
        context.update(log_res)
        await self._transition_run(run, WorkflowState.ANALYSED)

        # Step 3: Threat Classification
        step_class = StepExecution(
            step_name="Threat Classification & MITRE Mapping",
            agent_name=self.threat_agent.name,
            state="in_progress",
            started_at=datetime.now(timezone.utc).isoformat()
        )
        run.steps.append(step_class)
        self._save_run(run)
        await broadcast_run_update(run_id, {"event": "step_update", "step": step_class.model_dump()})

        class_res = await self._run_step_with_retry(
            step=step_class,
            fn=lambda: self.threat_agent.run(context, run_id=run_id),
            run=run
        )
        context.update(class_res)
        await self._transition_run(run, WorkflowState.CLASSIFIED)

        # Step 4: Prioritisation & Risk Scoring
        step_prio = StepExecution(
            step_name="Asset Risk Scoring & Severity Prioritisation",
            agent_name=self.prioritisation_agent.name,
            state="in_progress",
            started_at=datetime.now(timezone.utc).isoformat()
        )
        run.steps.append(step_prio)
        self._save_run(run)
        await broadcast_run_update(run_id, {"event": "step_update", "step": step_prio.model_dump()})

        prio_res = await self._run_step_with_retry(
            step=step_prio,
            fn=lambda: self.prioritisation_agent.run(context, run_id=run_id),
            run=run
        )
        context.update(prio_res)
        await self._transition_run(run, WorkflowState.PRIORITISED)

        # Step 5: Report Draft Generation
        step_rep = StepExecution(
            step_name="Triage Report Synthesis & Action Drafting",
            agent_name=self.report_agent.name,
            state="in_progress",
            started_at=datetime.now(timezone.utc).isoformat()
        )
        run.steps.append(step_rep)
        self._save_run(run)
        await broadcast_run_update(run_id, {"event": "step_update", "step": step_rep.model_dump()})

        rep_res = await self._run_step_with_retry(
            step=step_rep,
            fn=lambda: self.report_agent.run(context, run_id=run_id),
            run=run
        )
        context.update(rep_res)
        await self._transition_run(run, WorkflowState.REPORT_DRAFTED)

        # Step 6: Transition to Awaiting Analyst Review
        await self._transition_run(run, WorkflowState.AWAITING_ANALYST_REVIEW)

        # Save incident and sample report markdown
        incident_data = context.get("incident", {})
        self._save_incident(incident_data)

        # Save markdown report to docs/samples/<incident_id>.md
        md_text = context.get("report_markdown", "")
        if md_text:
            report_file = REPORTS_DIR / f"{incident_id}.md"
            with open(report_file, "w", encoding="utf-8") as f:
                f.write(md_text)

        await broadcast_run_update(run_id, {
            "event": "triage_complete",
            "run": run.model_dump(),
            "incident": incident_data
        })

        return {
            "run": run.model_dump(),
            "incident": incident_data,
            "report_markdown": md_text,
            "report_html": context.get("report_html", "")
        }

    async def _run_step_with_retry(
        self,
        step: StepExecution,
        fn: Callable[[], Dict[str, Any]],
        run: WorkflowRun,
        max_retries: int = 2
    ) -> Dict[str, Any]:
        attempts = 0
        while attempts <= max_retries:
            attempts += 1
            try:
                # Execute in threadpool to keep async event loop non-blocking
                result = await asyncio.to_thread(fn)
                step.state = "completed"
                step.completed_at = datetime.now(timezone.utc).isoformat()
                self._save_run(run)
                await broadcast_run_update(run.run_id, {"event": "step_update", "step": step.model_dump()})
                return result
            except Exception as e:
                step.retry_count = attempts
                step.error = str(e)
                if attempts <= max_retries:
                    step.state = "retrying"
                    self._save_run(run)
                    await broadcast_run_update(run.run_id, {"event": "step_update", "step": step.model_dump()})
                    await asyncio.sleep(0.05 * attempts)
                else:
                    # Max retries exceeded: flag degraded execution and continue with fallback
                    step.state = "degraded"
                    step.completed_at = datetime.now(timezone.utc).isoformat()
                    run.is_degraded = True
                    run.error_message = f"Step '{step.step_name}' operated in degraded state: {str(e)}"
                    self._save_run(run)
                    await broadcast_run_update(run.run_id, {"event": "step_update", "step": step.model_dump()})
                    # Return safe degraded fallback
                    return {"degraded_notes": f"Step '{step.step_name}' encountered an error and continued in degraded mode: {str(e)}"}

    async def _transition_run(self, run: WorkflowRun, next_state: WorkflowState):
        WorkflowStateMachine.validate_transition(run.current_state, next_state)
        run.current_state = next_state
        run.updated_at = datetime.now(timezone.utc).isoformat()
        self._save_run(run)
        await broadcast_run_update(run.run_id, {"event": "state_changed", "state": next_state.value})

    def _save_run(self, run: WorkflowRun):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO runs (run_id, incident_id, current_state, created_at, updated_at, steps_json, logs_count, is_degraded, error_message)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(run_id) DO UPDATE SET
                current_state = excluded.current_state,
                updated_at = excluded.updated_at,
                steps_json = excluded.steps_json,
                logs_count = excluded.logs_count,
                is_degraded = excluded.is_degraded,
                error_message = excluded.error_message
        """, (
            run.run_id,
            run.incident_id,
            run.current_state.value,
            run.created_at,
            run.updated_at,
            json.dumps([s.model_dump() for s in run.steps]),
            run.logs_count,
            1 if run.is_degraded else 0,
            run.error_message
        ))
        conn.commit()
        conn.close()

    def _save_incident(self, inc: Dict[str, Any]):
        if not inc or not inc.get("id"):
            return
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO incidents (
                id, title, created_at, updated_at, status, threat_category,
                severity, risk_score, confidence, reasoning, affected_assets_json,
                alert_ids_json, report_json, score_breakdown_json, mitre_techniques_json, analyst_review_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                updated_at = excluded.updated_at,
                status = excluded.status,
                threat_category = excluded.threat_category,
                severity = excluded.severity,
                risk_score = excluded.risk_score,
                confidence = excluded.confidence,
                reasoning = excluded.reasoning,
                affected_assets_json = excluded.affected_assets_json,
                alert_ids_json = excluded.alert_ids_json,
                report_json = excluded.report_json,
                score_breakdown_json = excluded.score_breakdown_json,
                mitre_techniques_json = excluded.mitre_techniques_json,
                analyst_review_json = excluded.analyst_review_json
        """, (
            inc.get("id"),
            inc.get("title", "Untitled Incident"),
            inc.get("created_at"),
            inc.get("updated_at"),
            inc.get("status", "RECEIVED"),
            inc.get("threat_category"),
            inc.get("severity"),
            inc.get("risk_score", 0),
            inc.get("confidence", 0.0),
            inc.get("reasoning"),
            json.dumps(inc.get("affected_assets", [])),
            json.dumps(inc.get("alert_ids", [])),
            json.dumps(inc.get("report", {})),
            json.dumps(inc.get("score_breakdown", {})),
            json.dumps(inc.get("mitre_techniques", [])),
            json.dumps(inc.get("analyst_review")) if inc.get("analyst_review") else None
        ))
        conn.commit()
        conn.close()

orchestrator = OrchestratorEngine()
