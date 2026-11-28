from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from app.models.incident import ThreatCategory

class LLMProvider(ABC):
    @abstractmethod
    def classify_threat(
        self,
        events: List[Dict[str, Any]],
        iocs: Dict[str, Any],
        patterns: List[str]
    ) -> Dict[str, Any]:
        """Returns threat category, confidence (0-100), and reasoning."""
        pass

    @abstractmethod
    def enrich_report(
        self,
        category: str,
        events: List[Dict[str, Any]],
        affected_assets: List[Dict[str, Any]],
        evidence: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Returns executive summary, recommended actions, and open questions."""
        pass
