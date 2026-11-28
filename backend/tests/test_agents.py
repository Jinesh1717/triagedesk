import pytest
from app.agents.log_analysis import LogAnalysisAgent
from app.agents.threat_classification import ThreatClassificationAgent
from app.agents.prioritisation import PrioritisationAgent
from app.agents.report_generation import ReportGenerationAgent
from app.data.scenarios import generate_scenario_1_brute_force

def test_log_analysis_agent():
    agent = LogAnalysisAgent()
    sc = generate_scenario_1_brute_force()
    context = {"raw_events": sc["events"]}
    out = agent.run(context, run_id="test_run_log")
    
    assert len(out["normalised_events"]) == len(sc["events"])
    assert "198.51.100.89" in out["iocs"]["ips"]
    assert len(out["patterns"]) >= 1
    assert any("Brute-Force Burst" in p for p in out["patterns"])
    assert "198.51.100.89" in out["threat_intel"]

def test_threat_classification_agent():
    agent = ThreatClassificationAgent()
    context = {
        "normalised_events": [{"event_type": "login_failed"}, {"event_type": "login_success"}],
        "threat_intel": {"198.51.100.89": {"tags": ["brute_force"]}},
        "patterns": ["Brute-Force Burst: 45 failed authentication attempts"]
    }
    out = agent.run(context, run_id="test_run_class")
    assert out["threat_category"] == "Brute Force"
    assert out["confidence"] >= 80.0
    assert len(out["mitre_techniques"]) >= 1

def test_prioritisation_agent():
    agent = PrioritisationAgent()
    context = {
        "threat_category": "Brute Force",
        "confidence": 95.0,
        "normalised_events": [{"host": "srv-prod-auth01", "timestamp": "2026-11-28T04:15:00Z"}] * 20,
        "iocs": {"hosts": ["srv-prod-auth01"], "ips": ["10.0.1.15"]}
    }
    out = agent.run(context, run_id="test_run_prio")
    assert out["highest_criticality"] == "Critical"
    assert out["risk_score"] >= 70
    assert out["severity"] in ["High", "Critical"]

def test_report_generation_agent():
    agent = ReportGenerationAgent()
    context = {
        "incident_id": "inc-unit-test",
        "threat_category": "Brute Force",
        "severity": "Critical",
        "risk_score": 90,
        "confidence": 95.0,
        "reasoning": "Adversary performed automated credential stuffing.",
        "score_breakdown": {"formula_explanation": "Sample formula"},
        "mitre_techniques": [{"id": "T1110", "name": "Brute Force", "tactic": "Credential Access", "description": "..."}],
        "affected_assets": [{"id": "srv-prod-auth01", "hostname": "auth01", "criticality": "Critical"}],
        "normalised_events": [{"id": "e1", "timestamp": "2026-11-28T10:00:00Z", "raw_message": "Logon failed"}],
        "iocs": {"ips": ["198.51.100.89"], "domains": [], "hashes": []},
        "threat_intel": {"198.51.100.89": {"reputation": "malicious"}},
        "patterns": ["Brute-Force Burst"]
    }
    out = agent.run(context, run_id="test_run_rep")
    assert "incident" in out
    assert "report" in out
    assert "report_markdown" in out
    report_dict = out["report"]
    assert report_dict["simulation_badge"] == "Simulation mode – read-only, no actions executed"
    assert len(report_dict["recommended_actions"]) >= 1
    # Check that human approval is strictly required
    for act in report_dict["recommended_actions"]:
        assert act["requires_human_approval"] is True
