from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.models.incident import ThreatCategory, MitreTechnique
from app.llm import get_llm_provider

class ThreatClassificationAgent(BaseAgent):
    name = "ThreatClassificationAgent"
    role_description = "Classifies threat type, assigns MITRE ATT&CK techniques, and calculates classifier confidence."

    def __init__(self):
        super().__init__()
        self.llm = get_llm_provider()

    def run(self, context: Dict[str, Any], run_id: str) -> Dict[str, Any]:
        events = context.get("normalised_events", [])
        iocs = context.get("threat_intel", {})
        patterns = context.get("patterns", [])

        # 1. LLM / Rule-Based Threat Classification
        classification_result = self.llm.classify_threat(
            events=events,
            iocs=iocs,
            patterns=patterns
        )

        category = classification_result.get("category", ThreatCategory.MALWARE.value)
        confidence = float(classification_result.get("confidence", 80.0))
        reasoning = classification_result.get("reasoning", "Standard threat telemetry matching.")
        is_fallback = classification_result.get("is_fallback", False)

        # 2. MITRE ATT&CK Mapping via ToolRegistry
        mitre_techniques_raw = self.registry.invoke(
            tool_name="mitre_map",
            input_args={"category_or_behavior": category},
            run_id=run_id,
            agent_name=self.name
        )

        mitre_list = [
            t.model_dump() if hasattr(t, "model_dump") else t
            for t in mitre_techniques_raw
        ]

        return {
            "threat_category": category,
            "confidence": confidence,
            "reasoning": reasoning,
            "mitre_techniques": mitre_list,
            "is_fallback_classifier": is_fallback
        }
