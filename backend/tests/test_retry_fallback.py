import pytest
import asyncio
from app.tools.registry import registry
from app.tools.base import FaultInjectionError
from app.config import settings
from app.orchestrator.engine import OrchestratorEngine
from app.llm.gemini import GeminiProvider

def test_tool_retry_and_fault_injection():
    # Enable fault injection for threat_intel_lookup with 1 failure (which should be retried and then succeed)
    settings.fault_injection_enabled = True
    settings.fault_tool_name = "threat_intel_lookup"
    settings.fault_failure_count = 1
    registry.fault_counters.clear()

    # Invoke tool: attempt 1 will trigger injected fault, attempt 2 will succeed
    res = registry.invoke(
        tool_name="threat_intel_lookup",
        input_args={"ioc": "198.51.100.23"},
        run_id="test_fault_run",
        agent_name="TestAgent",
        max_retries=2,
        backoff_seconds=0.01
    )
    assert res["found"] is True
    assert registry.fault_counters.get("threat_intel_lookup") == 1

    # Cleanup
    settings.fault_injection_enabled = False
    registry.fault_counters.clear()

def test_tool_failure_exceeds_retries():
    # Incur more failures than max_retries
    settings.fault_injection_enabled = True
    settings.fault_tool_name = "threat_intel_lookup"
    settings.fault_failure_count = 5
    registry.fault_counters.clear()

    with pytest.raises(Exception):
        registry.invoke(
            tool_name="threat_intel_lookup",
            input_args={"ioc": "198.51.100.23"},
            run_id="test_fault_run_fail",
            agent_name="TestAgent",
            max_retries=1,
            backoff_seconds=0.01
        )

    # Cleanup
    settings.fault_injection_enabled = False
    registry.fault_counters.clear()

def test_gemini_fallback_to_rule_based():
    # With dummy or invalid API key, GeminiProvider should gracefully fall back to RuleBasedProvider
    provider = GeminiProvider(api_key="invalid_fake_key_12345")
    res = provider.classify_threat(
        events=[{"event_type": "login_failed"}, {"event_type": "login_failed"}, {"event_type": "login_success"}],
        iocs={"198.51.100.89": {"tags": ["brute_force"]}},
        patterns=["Brute-Force Burst: 45 failed authentication attempts"]
    )
    assert res["category"] == "Brute Force"
    assert res["is_fallback"] is True
