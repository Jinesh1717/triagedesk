import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any

def get_base_noise_events(start_dt: datetime, count: int = 15) -> List[Dict[str, Any]]:
    """Generates realistic background enterprise noise (normal IT traffic)."""
    noise = []
    normal_users = ["alice.ops", "charlie.marketing", "svc_backup", "dave.finance"]
    normal_hosts = ["ws-eng-109", "ws-finance-042", "srv-dev-test01"]
    
    for i in range(count):
        t = (start_dt + timedelta(minutes=i * 4)).isoformat() + "Z"
        noise.append({
            "id": f"noise-{uuid.uuid4().hex[:6]}",
            "timestamp": t,
            "source_type": "firewall",
            "event_type": "traffic_allowed",
            "source_ip": f"10.0.3.{10 + (i % 20)}",
            "destination_ip": "10.0.1.20",
            "destination_port": 443,
            "host": normal_hosts[i % len(normal_hosts)],
            "user": normal_users[i % len(normal_users)],
            "bytes_transferred": 1200 + (i * 350),
            "status": "allowed",
            "message": f"Normal internal HTTPS traffic allowed from 10.0.3.{10 + (i % 20)} to 10.0.1.20:443"
        })
    return noise

def generate_scenario_1_brute_force() -> Dict[str, Any]:
    """Scenario 1: SSH/RDP brute force followed by successful login."""
    base_dt = datetime(2026, 11, 28, 4, 15, 0)
    events = []
    attacker_ip = "198.51.100.89"  # RFC 5737
    target_host = "srv-prod-auth01"
    target_ip = "10.0.1.15"

    # 45 rapid failed login attempts
    usernames = ["admin", "root", "administrator", "guest", "service_account", "svc_auth"]
    for i in range(45):
        t = (base_dt + timedelta(seconds=i * 2)).isoformat() + "Z"
        user = usernames[i % len(usernames)]
        events.append({
            "id": f"bf-fail-{i+1:03d}",
            "timestamp": t,
            "source_type": "auth",
            "event_type": "login_failed",
            "source_ip": attacker_ip,
            "source_port": 49152 + i,
            "destination_ip": target_ip,
            "destination_port": 22,
            "host": target_host,
            "user": user,
            "status": "failure",
            "message": f"Failed SSH password authentication for invalid/valid user {user} from {attacker_ip} port {49152 + i}"
        })

    # Event 46: Successful login
    succ_time = (base_dt + timedelta(seconds=95)).isoformat() + "Z"
    events.append({
        "id": "bf-succ-046",
        "timestamp": succ_time,
        "source_type": "auth",
        "event_type": "login_success",
        "source_ip": attacker_ip,
        "source_port": 49200,
        "destination_ip": target_ip,
        "destination_port": 22,
        "host": target_host,
        "user": "administrator",
        "status": "success",
        "message": f"Accepted password for administrator from {attacker_ip} port 49200 ssh2"
    })

    # Add background noise
    events.extend(get_base_noise_events(base_dt, 10))

    return {
        "id": "scenario-1-brute-force",
        "name": "SSH/RDP Brute Force with Eventual Compromise",
        "expected_category": "Brute Force",
        "expected_severity": "Critical",
        "target_asset": target_host,
        "description": "Adversary conducts automated credential stuffing against Domain Controller, followed by successful admin session.",
        "events": events
    }

def generate_scenario_2_phishing() -> Dict[str, Any]:
    """Scenario 2: Phishing email with malicious link click."""
    base_dt = datetime(2026, 11, 28, 9, 30, 0)
    events = []
    victim_user = "jane.doe"
    victim_host = "ws-finance-042"
    victim_ip = "10.0.3.42"
    phish_domain = "evil-phish-portal.example.com"
    phish_ip = "198.51.100.72"

    # Email gateway log
    events.append({
        "id": "phish-email-001",
        "timestamp": base_dt.isoformat() + "Z",
        "source_type": "generic",
        "event_type": "email_delivered",
        "source_ip": "198.51.100.5",
        "user": victim_user,
        "host": "mail-gw01.corp.internal",
        "domain": phish_domain,
        "status": "delivered",
        "message": f"Inbound email subject 'Urgent: Pending Invoice Verification' delivered to {victim_user}@corp.internal containing URL https://{phish_domain}/login"
    })

    # DNS query from victim machine
    events.append({
        "id": "phish-dns-002",
        "timestamp": (base_dt + timedelta(minutes=4, seconds=12)).isoformat() + "Z",
        "source_type": "dns",
        "event_type": "dns_query",
        "source_ip": victim_ip,
        "host": victim_host,
        "user": victim_user,
        "domain": phish_domain,
        "status": "resolved",
        "message": f"Standard query A {phish_domain} resolved to {phish_ip}"
    })

    # Web proxy HTTP GET request to phishing site
    for step in range(5):
        t = (base_dt + timedelta(minutes=4, seconds=15 + step * 10)).isoformat() + "Z"
        events.append({
            "id": f"phish-web-{step+3:03d}",
            "timestamp": t,
            "source_type": "web_waf",
            "event_type": "http_request",
            "source_ip": victim_ip,
            "destination_ip": phish_ip,
            "host": victim_host,
            "user": victim_user,
            "domain": phish_domain,
            "bytes_transferred": 4200,
            "status": "200 OK",
            "message": f"POST https://{phish_domain}/api/credentials HTTP/1.1 submitted credentials from {victim_ip}"
        })

    events.extend(get_base_noise_events(base_dt, 15))

    return {
        "id": "scenario-2-phishing",
        "name": "Spearphishing Email with Credential Harvesting Portal",
        "expected_category": "Phishing",
        "expected_severity": "High",
        "target_asset": victim_host,
        "description": "Employee receives deceptive billing email, resolves credential harvesting domain, and submits credentials.",
        "events": events
    }

def generate_scenario_3_malware_c2() -> Dict[str, Any]:
    """Scenario 3: Malware execution with C2 beaconing."""
    base_dt = datetime(2026, 11, 28, 10, 15, 0)
    events = []
    host = "ws-eng-109"
    ip = "10.0.3.109"
    user = "bob.builder"
    c2_domain = "c2-updater.example.org"
    c2_ip = "198.51.100.23"
    malware_hash = "d41d8cd98f00b204e9800998ecf8427e0123456789abcdef0123456789abcdef"

    # Process execution
    events.append({
        "id": "malware-proc-001",
        "timestamp": base_dt.isoformat() + "Z",
        "source_type": "endpoint",
        "event_type": "process_create",
        "host": host,
        "source_ip": ip,
        "user": user,
        "process_name": "powershell.exe",
        "command_line": f"powershell.exe -nop -w hidden -enc aW52b2tlLWV4cHJlc3Npb24... -file_hash {malware_hash}",
        "file_hash": malware_hash,
        "status": "executed",
        "message": f"Suspicious encoded PowerShell process spawned from temporary user folder on {host}"
    })

    # Repeated regular C2 beaconing intervals (e.g. every 30 seconds)
    for i in range(25):
        t = (base_dt + timedelta(seconds=10 + i * 30)).isoformat() + "Z"
        events.append({
            "id": f"c2-beacon-{i+2:03d}",
            "timestamp": t,
            "source_type": "dns",
            "event_type": "dns_beacon",
            "source_ip": ip,
            "destination_ip": c2_ip,
            "host": host,
            "domain": c2_domain,
            "bytes_transferred": 350 + (i % 5) * 20,
            "status": "beacon_established",
            "message": f"Periodic regular beaconing DNS query to {c2_domain} ({c2_ip}) from process powershell.exe"
        })

    events.extend(get_base_noise_events(base_dt, 12))

    return {
        "id": "scenario-3-malware-c2",
        "name": "Endpoint Malware Execution with C2 Beaconing Loop",
        "expected_category": "Malware",
        "expected_severity": "High",
        "target_asset": host,
        "description": "Suspicious encoded process launch establishing 30s jittered outbound C2 beaconing channel.",
        "events": events
    }

def generate_scenario_4_priv_esc() -> Dict[str, Any]:
    """Scenario 4: Privilege escalation on a production database server."""
    base_dt = datetime(2026, 11, 28, 2, 45, 0)
    events = []
    host = "srv-prod-db01"
    ip = "10.0.1.10"
    user = "app_service"
    mimikatz_hash = "a6c5f7823901bde334f59012cdbf1092a83c7491d9043210abef772390184421"

    # Step 1: Web shell executing whoami
    events.append({
        "id": "pe-cmd-001",
        "timestamp": base_dt.isoformat() + "Z",
        "source_type": "endpoint",
        "event_type": "command_execution",
        "host": host,
        "source_ip": ip,
        "user": user,
        "process_name": "bash",
        "command_line": "whoami; id; sudo -l",
        "status": "success",
        "message": f"Low-privilege service account {user} running enumeration commands on production database"
    })

    # Step 2: Kernel exploit attempt or Sudo privilege abuse
    events.append({
        "id": "pe-exploit-002",
        "timestamp": (base_dt + timedelta(seconds=20)).isoformat() + "Z",
        "source_type": "endpoint",
        "event_type": "privilege_escalation_attempt",
        "host": host,
        "source_ip": ip,
        "user": user,
        "file_hash": mimikatz_hash,
        "process_name": "sudoedit",
        "command_line": f"sudoedit -s /etc/shadow -hash {mimikatz_hash}",
        "status": "root_acquired",
        "message": f"Exploitation of local elevation mechanism detected. UID switched from 1001 ({user}) to 0 (root)"
    })

    # Step 3: Sensitive file access
    for i in range(10):
        t = (base_dt + timedelta(seconds=35 + i * 5)).isoformat() + "Z"
        events.append({
            "id": f"pe-file-{i+3:03d}",
            "timestamp": t,
            "source_type": "endpoint",
            "event_type": "sensitive_file_read",
            "host": host,
            "source_ip": ip,
            "user": "root",
            "process_name": "cat",
            "command_line": f"cat /etc/security/db_credentials_{i}.key",
            "status": "success",
            "message": f"Root process reading database credentials and private key files on {host}"
        })

    events.extend(get_base_noise_events(base_dt, 10))

    return {
        "id": "scenario-4-priv-esc",
        "name": "Kernel / Sudo Exploitation for Local Root Privilege Escalation",
        "expected_category": "Privilege Escalation",
        "expected_severity": "Critical",
        "target_asset": host,
        "description": "Service account breaches containment to gain root privileges on Tier-0 Production Database.",
        "events": events
    }

def generate_scenario_5_data_exfiltration() -> Dict[str, Any]:
    """Scenario 5: Large off-hours data exfiltration."""
    base_dt = datetime(2026, 11, 28, 3, 10, 0)
    events = []
    host = "srv-file-share01"
    ip = "10.0.2.5"
    user = "svc_backup_compromised"
    dest_ip = "203.0.113.45"
    dest_domain = "dropzone-exfil.example.net"

    # Multi-gigabyte outbound transfers in rapid bursts during 3:00 AM
    for i in range(30):
        t = (base_dt + timedelta(seconds=i * 15)).isoformat() + "Z"
        bytes_burst = 85_000_000 + (i * 2_500_000)  # ~85MB to ~160MB per chunk = ~3.5 GB total
        events.append({
            "id": f"exfil-flow-{i+1:03d}",
            "timestamp": t,
            "source_type": "firewall",
            "event_type": "outbound_data_spike",
            "source_ip": ip,
            "source_port": 52100 + i,
            "destination_ip": dest_ip,
            "destination_port": 443,
            "host": host,
            "user": user,
            "domain": dest_domain,
            "bytes_transferred": bytes_burst,
            "status": "transmitted",
            "message": f"Large anomalous outbound egress transfer of {bytes_burst // 1_000_000}MB to {dest_domain} ({dest_ip}) outside business hours"
        })

    events.extend(get_base_noise_events(base_dt, 12))

    return {
        "id": "scenario-5-data-exfiltration",
        "name": "High-Volume Off-Hours Corporate Data Exfiltration",
        "expected_category": "Data Exfiltration",
        "expected_severity": "Critical",
        "target_asset": host,
        "description": "Multi-gigabyte data transfer from file server to unapproved external cloud dropzone at 3 AM.",
        "events": events
    }

def generate_scenario_6_benign_scanner() -> Dict[str, Any]:
    """Scenario 6: Benign false positive - internal vulnerability scanner."""
    base_dt = datetime(2026, 11, 28, 11, 0, 0)
    events = []
    scanner_host = "scanner-it-sec01"
    scanner_ip = "10.0.100.50"
    user = "secops_audit_scanner"

    # Port scans and banner grabs across internal dev servers
    ports = [21, 22, 23, 25, 80, 110, 143, 443, 445, 1433, 3306, 3389, 5432, 8080, 8443, 9000, 9200, 27017]
    for idx, port in enumerate(ports * 3):
        t = (base_dt + timedelta(seconds=idx * 2)).isoformat() + "Z"
        events.append({
            "id": f"scan-probe-{idx+1:03d}",
            "timestamp": t,
            "source_type": "firewall",
            "event_type": "port_scan_probe",
            "source_ip": scanner_ip,
            "source_port": 35000 + idx,
            "destination_ip": "10.0.99.12",
            "destination_port": port,
            "host": scanner_host,
            "user": user,
            "status": "probed",
            "message": f"SYN scan probe port {port} from authorized IT security scanner {scanner_ip}"
        })

    events.extend(get_base_noise_events(base_dt, 10))

    return {
        "id": "scenario-6-benign-scanner",
        "name": "Scheduled IT Vulnerability Assessment Scan (Benign)",
        "expected_category": "Benign/False Positive",
        "expected_severity": "Info",
        "target_asset": scanner_host,
        "description": "Internal authorized vulnerability scanning appliance performing scheduled compliance audit.",
        "events": events
    }

ALL_SCENARIOS = {
    "scenario-1-brute-force": generate_scenario_1_brute_force,
    "scenario-2-phishing": generate_scenario_2_phishing,
    "scenario-3-malware-c2": generate_scenario_3_malware_c2,
    "scenario-4-priv-esc": generate_scenario_4_priv_esc,
    "scenario-5-data-exfiltration": generate_scenario_5_data_exfiltration,
    "scenario-6-benign-scanner": generate_scenario_6_benign_scanner,
}

def load_all_scenarios_events() -> List[Dict[str, Any]]:
    all_evts = []
    for gen_fn in ALL_SCENARIOS.values():
        sc = gen_fn()
        all_evts.extend(sc["events"])
    return all_evts
