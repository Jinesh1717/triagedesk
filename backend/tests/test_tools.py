import pytest
from app.tools.registry import registry
from app.tools.base import ToolValidationError
from app.tools.parse_log import ParseLogTool
from app.tools.extract_iocs import ExtractIOCsTool
from app.tools.threat_intel_lookup import ThreatIntelLookupTool
from app.tools.mitre_map import MitreMapTool
from app.tools.score_risk import ScoreRiskTool, derive_severity
from app.tools.generate_report import GenerateReportTool
from app.models.incident import Severity

def test_parse_log_json():
    tool = ParseLogTool()
    raw = '{"source_ip": "198.51.100.23", "event_type": "login_failed", "host": "srv-prod-auth01", "source_type": "auth", "message": "Failed login"}'
    evt = tool.run(raw)
    assert evt.source_ip == "198.51.100.23"
    assert evt.event_type == "login_failed"
    assert evt.host == "srv-prod-auth01"
    assert evt.source_type.value == "auth"

def test_parse_log_syslog_kv():
    tool = ParseLogTool()
    raw = 'timestamp=2026-11-28T10:00:00Z host=srv-prod-db01 src_ip=10.0.1.10 action=privilege_escalation_attempt message="Sudo exploitation"'
    evt = tool.run(raw)
    assert evt.source_ip == "10.0.1.10"
    assert evt.host == "srv-prod-db01"
    assert evt.event_type == "privilege_escalation_attempt"

def test_parse_log_validation_error():
    tool = ParseLogTool()
    with pytest.raises(ToolValidationError):
        tool.run("")
    with pytest.raises(ToolValidationError):
        tool.run(None)

def test_extract_iocs():
    tool = ExtractIOCsTool()
    events = [
        {
            "source_ip": "198.51.100.89",
            "destination_ip": "10.0.1.15",
            "host": "srv-prod-auth01",
            "user": "administrator",
            "file_hash": "a6c5f7823901bde334f59012cdbf1092a83c7491d9043210abef772390184421",
            "raw_message": "Connecting to evil-phish-portal.example.com"
        }
    ]
    iocs = tool.run(events)
    assert "198.51.100.89" in iocs.ips
    assert "10.0.1.15" in iocs.ips
    assert "evil-phish-portal.example.com" in iocs.domains
    assert "a6c5f7823901bde334f59012cdbf1092a83c7491d9043210abef772390184421" in iocs.hashes
    assert "administrator" in iocs.users
    assert "srv-prod-auth01" in iocs.hosts

def test_threat_intel_lookup():
    tool = ThreatIntelLookupTool()
    # Known simulated IP
    res = tool.run("198.51.100.23")
    assert res["found"] is True
    assert res["reputation"] == "malicious"
    assert "c2" in res["tags"]

    # Known benign scanner
    benign_res = tool.run("10.0.100.50")
    assert benign_res["found"] is True
    assert benign_res["reputation"] == "benign"

    # Unknown IP
    unknown_res = tool.run("192.0.2.199")
    assert unknown_res["found"] is False
    assert unknown_res["confidence"] == 0

def test_mitre_map():
    tool = MitreMapTool()
    techniques = tool.run("Brute Force")
    assert len(techniques) >= 1
    tech_ids = [t.id for t in techniques]
    assert "T1110" in tech_ids

    # Direct keyword match
    exfil_tech = tool.run("Data Exfiltration")
    assert any("T1048" == t.id for t in exfil_tech)

def test_score_risk():
    tool = ScoreRiskTool()
    # Critical threat on Critical asset with high volume
    breakdown = tool.run(
        category="Data Exfiltration",
        asset_criticality="Critical",
        confidence=95.0,
        event_count=30,
        is_off_hours=True
    )
    assert breakdown.final_score >= 85
    assert derive_severity(breakdown.final_score, "Data Exfiltration") == Severity.CRITICAL

    # Benign scan on low asset
    benign_breakdown = tool.run(
        category="Benign/False Positive",
        asset_criticality="Low",
        confidence=99.0,
        event_count=50
    )
    assert benign_breakdown.final_score < 15
    assert derive_severity(benign_breakdown.final_score, "Benign/False Positive") == Severity.INFO

def test_generate_report():
    tool = GenerateReportTool()
    res = tool.run(
        incident_id="inc-test-01",
        title="Test Incident Title",
        category="Brute Force",
        severity="Critical",
        risk_score=92,
        score_breakdown={"formula_explanation": "Test Formula"},
        mitre_techniques=[{"id": "T1110", "name": "Brute Force", "tactic": "Credential Access", "description": "Desc"}],
        affected_assets=[{"id": "srv-prod-auth01", "hostname": "auth01", "ip": "10.0.1.15", "criticality": "Critical"}],
        timeline=[{"timestamp": "2026-11-28T10:00:00Z", "source": "auth", "event_id": "e1", "description": "Failed"}],
        evidence=[{"ioc_type": "IP", "value": "198.51.100.89", "context": "Attacker", "reputation": "malicious"}],
        recommended_actions=[{"action_id": "ACT-1", "title": "Reset password", "description": "Reset password", "requires_human_approval": True}],
        open_questions=["Did MFA fire?"],
        reasoning="Test summary."
    )
    assert "markdown" in res
    assert "html" in res
    assert "Simulation mode – read-only, no actions executed" in res["markdown"]
    assert "inc-test-01" in res["markdown"]
