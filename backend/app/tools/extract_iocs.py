import re
from typing import List, Dict, Any, Union
from app.tools.base import BaseTool, ToolValidationError
from app.models.events import ExtractedIOCs, NormalisedEvent

IPV4_PATTERN = re.compile(r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b')
SHA256_PATTERN = re.compile(r'\b[a-fA-F0-9]{64}\b')
DOMAIN_PATTERN = re.compile(r'\b(?:[a-zA-Z0-9-]+\.)+(?:com|org|net|internal|corp|io|biz|xyz|info)\b')

class ExtractIOCsTool(BaseTool):
    name = "extract_iocs"
    description = "Extracts Indicators of Compromise (IPs, domains, hashes, users, hosts) from events."

    def run(self, events: List[Union[NormalisedEvent, Dict[str, Any]]]) -> ExtractedIOCs:
        if not isinstance(events, list):
            raise ToolValidationError(f"Expected list of events, got {type(events).__name__}")

        ips = set()
        domains = set()
        hashes = set()
        users = set()
        hosts = set()

        for evt in events:
            # Handle both NormalisedEvent object or dict
            item = evt.model_dump() if hasattr(evt, "model_dump") else (evt if isinstance(evt, dict) else {})
            
            # Direct field mapping
            if item.get("source_ip"):
                ips.add(item["source_ip"])
            if item.get("destination_ip"):
                ips.add(item["destination_ip"])
            if item.get("user"):
                users.add(item["user"])
            if item.get("host"):
                hosts.add(item["host"])
            if item.get("domain"):
                domains.add(item["domain"])
            if item.get("file_hash"):
                hashes.add(item["file_hash"].lower())

            # Also scan raw_message and command_line for embedded IOCs
            text_blobs = [str(item.get("raw_message", "")), str(item.get("command_line", ""))]
            for blob in text_blobs:
                for ip in IPV4_PATTERN.findall(blob):
                    if not ip.startswith("127.") and ip != "0.0.0.0":
                        ips.add(ip)
                for h in SHA256_PATTERN.findall(blob):
                    hashes.add(h.lower())
                for d in DOMAIN_PATTERN.findall(blob):
                    domains.add(d.lower())

        return ExtractedIOCs(
            ips=sorted(list(ips)),
            domains=sorted(list(domains)),
            hashes=sorted(list(hashes)),
            users=sorted(list(users)),
            hosts=sorted(list(hosts))
        )
