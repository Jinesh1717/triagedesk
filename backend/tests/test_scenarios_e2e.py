import pytest
from app.orchestrator.engine import OrchestratorEngine
from app.data.scenarios import (
    generate_scenario_1_brute_force,
    generate_scenario_2_phishing,
    generate_scenario_3_malware_c2,
    generate_scenario_4_priv_esc,
    generate_scenario_5_data_exfiltration,
    generate_scenario_6_benign_scanner
)

@pytest.mark.asyncio
async def test_scenario_1_brute_force_e2e():
    engine = OrchestratorEngine()
    sc = generate_scenario_1_brute_force()
    res = await engine.execute_triage_run(raw_events=sc["events"], run_id="e2e-sc1")

    assert res["run"]["current_state"] == "AWAITING_ANALYST_REVIEW"
    inc = res["incident"]
    assert inc["threat_category"] == "Brute Force"
    assert inc["severity"] in ["High", "Critical"]
    assert inc["risk_score"] >= 65
    assert len(inc["mitre_techniques"]) >= 1

@pytest.mark.asyncio
async def test_scenario_2_phishing_e2e():
    engine = OrchestratorEngine()
    sc = generate_scenario_2_phishing()
    res = await engine.execute_triage_run(raw_events=sc["events"], run_id="e2e-sc2")

    inc = res["incident"]
    assert inc["threat_category"] == "Phishing"
    assert inc["severity"] in ["Medium", "High", "Critical"]
    assert inc["risk_score"] >= 50

@pytest.mark.asyncio
async def test_scenario_3_malware_c2_e2e():
    engine = OrchestratorEngine()
    sc = generate_scenario_3_malware_c2()
    res = await engine.execute_triage_run(raw_events=sc["events"], run_id="e2e-sc3")

    inc = res["incident"]
    assert inc["threat_category"] == "Malware"
    assert inc["severity"] in ["High", "Critical"]
    assert inc["risk_score"] >= 65

@pytest.mark.asyncio
async def test_scenario_4_priv_esc_e2e():
    engine = OrchestratorEngine()
    sc = generate_scenario_4_priv_esc()
    res = await engine.execute_triage_run(raw_events=sc["events"], run_id="e2e-sc4")

    inc = res["incident"]
    assert inc["threat_category"] == "Privilege Escalation"
    assert inc["severity"] in ["High", "Critical"]
    assert inc["risk_score"] >= 75

@pytest.mark.asyncio
async def test_scenario_5_data_exfiltration_e2e():
    engine = OrchestratorEngine()
    sc = generate_scenario_5_data_exfiltration()
    res = await engine.execute_triage_run(raw_events=sc["events"], run_id="e2e-sc5")

    inc = res["incident"]
    assert inc["threat_category"] == "Data Exfiltration"
    assert inc["severity"] == "Critical"
    assert inc["risk_score"] >= 80

@pytest.mark.asyncio
async def test_scenario_6_benign_scanner_e2e():
    engine = OrchestratorEngine()
    sc = generate_scenario_6_benign_scanner()
    res = await engine.execute_triage_run(raw_events=sc["events"], run_id="e2e-sc6")

    inc = res["incident"]
    assert inc["threat_category"] == "Benign/False Positive"
    assert inc["severity"] == "Info"
    assert inc["risk_score"] <= 20
