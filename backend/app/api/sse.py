import asyncio
import json
from typing import AsyncGenerator
from sse_starlette.sse import ServerSentEvent
from app.orchestrator import subscribe_to_run, unsubscribe_from_run

async def sse_event_generator(run_id: str) -> AsyncGenerator[ServerSentEvent, None]:
    queue = subscribe_to_run(run_id)
    try:
        # Initial ping
        yield ServerSentEvent(data=json.dumps({"event": "connected", "run_id": run_id}), event="ping")
        while True:
            # Wait for events from orchestrator
            try:
                data = await asyncio.wait_for(queue.get(), timeout=20.0)
                yield ServerSentEvent(data=json.dumps(data), event="message")
                if data.get("event") == "triage_complete":
                    break
            except asyncio.TimeoutError:
                # Keep-alive heartbeat
                yield ServerSentEvent(data=json.dumps({"event": "heartbeat"}), event="ping")
    finally:
        unsubscribe_from_run(run_id, queue)
