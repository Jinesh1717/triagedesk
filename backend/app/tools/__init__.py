from app.tools.registry import registry
from app.tools.parse_log import ParseLogTool
from app.tools.extract_iocs import ExtractIOCsTool
from app.tools.threat_intel_lookup import ThreatIntelLookupTool
from app.tools.mitre_map import MitreMapTool
from app.tools.score_risk import ScoreRiskTool, derive_severity
from app.tools.generate_report import GenerateReportTool

# Register all tools once
registry.register(ParseLogTool())
registry.register(ExtractIOCsTool())
registry.register(ThreatIntelLookupTool())
registry.register(MitreMapTool())
registry.register(ScoreRiskTool())
registry.register(GenerateReportTool())

__all__ = [
    "registry",
    "ParseLogTool",
    "ExtractIOCsTool",
    "ThreatIntelLookupTool",
    "MitreMapTool",
    "ScoreRiskTool",
    "derive_severity",
    "GenerateReportTool"
]
