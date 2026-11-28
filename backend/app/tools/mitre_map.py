import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from app.tools.base import BaseTool, ToolValidationError
from app.models.incident import MitreTechnique
from app.config import DATA_DIR

class MitreMapTool(BaseTool):
    name = "mitre_map"
    description = "Maps observed categories or behaviors to MITRE ATT&CK techniques using local taxonomy."

    def __init__(self):
        self._mitre_cache: Optional[Dict[str, Any]] = None

    def _load_data(self) -> Dict[str, Any]:
        if self._mitre_cache is None:
            mitre_file = DATA_DIR / "mitre_attack.json"
            if not mitre_file.exists():
                return {"techniques": {}, "category_mappings": {}}
            with open(mitre_file, "r", encoding="utf-8") as f:
                self._mitre_cache = json.load(f)
        return self._mitre_cache

    def run(self, category_or_behavior: str) -> List[MitreTechnique]:
        if not category_or_behavior or not isinstance(category_or_behavior, str):
            raise ToolValidationError("category_or_behavior must be a non-empty string")

        data = self._load_data()
        techniques_dict = data.get("techniques", {})
        category_mappings = data.get("category_mappings", {})

        target = category_or_behavior.strip()
        matched_ids = set()

        # Check direct category match
        for cat, ids in category_mappings.items():
            if cat.lower() == target.lower():
                matched_ids.update(ids)

        # Check behavior keyword match across technique descriptions and names
        if not matched_ids:
            query_lower = target.lower()
            for tech_id, info in techniques_dict.items():
                if (query_lower in info.get("name", "").lower() or
                    query_lower in info.get("category", "").lower() or
                    query_lower in info.get("description", "").lower()):
                    matched_ids.add(tech_id)

        # Default fallback if nothing matched
        if not matched_ids:
            matched_ids.add("T1059")

        results: List[MitreTechnique] = []
        for tid in sorted(list(matched_ids)):
            tinfo = techniques_dict.get(tid, {
                "id": tid,
                "name": "General Adversary Technique",
                "tactic": "Execution",
                "description": "Observed activity aligns with standard adversary tactics."
            })
            results.append(MitreTechnique(
                id=tinfo["id"],
                name=tinfo["name"],
                tactic=tinfo["tactic"],
                description=tinfo["description"]
            ))

        return results
