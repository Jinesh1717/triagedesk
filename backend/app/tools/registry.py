import time
import traceback
from typing import Dict, Any, Optional
from app.tools.base import BaseTool, ToolValidationError, ToolExecutionError, FaultInjectionError
from app.database import log_tool_call
from app.config import settings

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        self.fault_counters: Dict[str, int] = {}

    def register(self, tool: BaseTool):
        if not tool.name:
            raise ValueError(f"Tool {tool} has no name defined.")
        self._tools[tool.name] = tool

    def get(self, name: str) -> Optional[BaseTool]:
        return self._tools.get(name)

    def invoke(
        self,
        tool_name: str,
        input_args: Dict[str, Any],
        run_id: str = "manual_run",
        agent_name: str = "orchestrator",
        max_retries: int = 2,
        backoff_seconds: float = 0.05
    ) -> Any:
        tool = self.get(tool_name)
        if not tool:
            raise ToolValidationError(f"Tool '{tool_name}' is not registered in ToolRegistry.")

        # Check fault injection demo toggle
        should_inject_fault = (
            settings.fault_injection_enabled and
            settings.fault_tool_name == tool_name
        )

        attempts = 0
        last_error: Optional[Exception] = None

        while attempts <= max_retries:
            attempts += 1
            start_time = time.time()
            try:
                # If fault injection active for this tool, fail configured number of times
                if should_inject_fault:
                    current_fault_count = self.fault_counters.get(tool_name, 0)
                    if current_fault_count < settings.fault_failure_count:
                        self.fault_counters[tool_name] = current_fault_count + 1
                        raise FaultInjectionError(
                            f"[DEMO FAULT INJECTED] Simulated failure in '{tool_name}' "
                            f"(attempt {attempts}/{max_retries + 1})."
                        )

                # Execute actual tool logic
                result = tool.run(**input_args)
                duration_ms = round((time.time() - start_time) * 1000, 2)

                # Prepare summary for structured log
                output_summary = self._summarize_output(result)

                log_tool_call(
                    run_id=run_id,
                    agent=agent_name,
                    tool=tool_name,
                    input_payload=input_args,
                    output_summary=output_summary,
                    duration_ms=duration_ms,
                    status="success"
                )
                return result

            except Exception as e:
                duration_ms = round((time.time() - start_time) * 1000, 2)
                last_error = e
                is_retryable = attempts <= max_retries
                status = "retry" if is_retryable else "error"

                log_tool_call(
                    run_id=run_id,
                    agent=agent_name,
                    tool=tool_name,
                    input_payload=input_args,
                    output_summary={"error_type": type(e).__name__, "message": str(e)},
                    duration_ms=duration_ms,
                    status=status,
                    error_message=f"Attempt {attempts}: {str(e)}"
                )

                if is_retryable:
                    time.sleep(backoff_seconds * attempts)
                else:
                    if isinstance(e, (ToolValidationError, ToolExecutionError)):
                        raise e
                    raise ToolExecutionError(f"Tool '{tool_name}' failed after {attempts} attempts: {str(e)}") from e

    def _summarize_output(self, result: Any) -> Dict[str, Any]:
        if result is None:
            return {"status": "none"}
        if hasattr(result, "model_dump"):
            dump = result.model_dump()
            return {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in list(dump.items())[:6]}
        if isinstance(result, list):
            return {"count": len(result), "sample": [str(x)[:80] for x in result[:3]]}
        if isinstance(result, dict):
            return {k: (len(v) if isinstance(v, (list, dict)) else str(v)[:80]) for k, v in list(result.items())[:6]}
        return {"result": str(result)[:100]}

# Global tool registry instance
registry = ToolRegistry()
