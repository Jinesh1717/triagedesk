import json
from pathlib import Path
from typing import Dict, Any, Optional
from app.tools.base import BaseTool, ToolValidationError
from app.config import DATA_DIR

class ThreatIntelLookupTool(BaseTool):
    name = "threat_intel_lookup"
    description = "Performs offline lookup of an IOC (IP, domain, hash) against local simulated threat intelligence."

    def __init__(self):
        self._intel_cache: Optional[Dict[str, Any]] = None

    def _load_intel(self) -> Dict[str, Any]:
        if self._intel_cache is None:
            intel_file = DATA_DIR / "threat_intel.json"
            if not intel_file.exists():
                return {}
            with open(intel_file, "r", encoding="utf-8") as f:
                self._intel_cache = json.load(f).get("iocs", {})
        return self._intel_cache

    def run(self, ioc: str) -> Dict[str, Any]:
        if not ioc or not isinstance(ioc, str):
            raise ToolValidationError("IOC string must be provided and non-empty")

        cleaned_ioc = ioc.strip()
        intel_db = self._load_intel()

        # Direct match or case-insensitive match
        match = intel_db.get(cleaned_ioc)
        if not match:
            for k, v in intel_db.items():
                if k.lower() == cleaned_ioc.lower():
                    match = v
                    break

        if match:
            return {
                "ioc": cleaned_ioc,
                "found": True,
                "type": match.get("type", "unknown"),
                "reputation": match.get("reputation", "suspicious"),
                "threat_actor": match.get("threat_actor", "Simulated-Adversary"),
                "malware_family": match.get("malware_family", "Generic-Sim"),
                "confidence": match.get("confidence", 75),
                "tags": match.get("tags", []),
                "notes": match.get("notes", "Simulated intelligence match"),
                "source": "Local-Simulated-Feed"
            }

        # Safe fallback for unknown IOCs
        return {
            "ioc": cleaned_ioc,
            "found": False,
            "type": "unknown",
            "reputation": "neutral",
            "threat_actor": None,
            "malware_family": None,
            "confidence": 0,
            "tags": [],
            "notes": "No simulated threat intel record on file for this indicator",
            "source": "Local-Simulated-Feed"
        }
