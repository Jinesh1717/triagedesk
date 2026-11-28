import math
from typing import Dict, Any, Optional
from app.tools.base import BaseTool, ToolValidationError
from app.models.incident import ScoreBreakdown, Severity

class ScoreRiskTool(BaseTool):
    name = "score_risk"
    description = "Computes a transparent 0-100 risk score and severity from incident features."

    CATEGORY_WEIGHTS: Dict[str, float] = {
        "Data Exfiltration": 95.0,
        "Malware": 90.0,
        "Privilege Escalation": 85.0,
        "Phishing": 75.0,
        "Brute Force": 70.0,
        "Recon/Port Scan": 40.0,
        "Benign/False Positive": 5.0
    }

    ASSET_WEIGHTS: Dict[str, float] = {
        "Critical": 100.0,
        "High": 80.0,
        "Medium": 55.0,
        "Low": 25.0
    }

    def run(
        self,
        category: str,
        asset_criticality: str = "Medium",
        confidence: float = 75.0,
        event_count: int = 1,
        is_off_hours: bool = False
    ) -> ScoreBreakdown:
        if not category:
            raise ToolValidationError("category must be specified")

        # 1. Threat Category Score (35% weight)
        cat_base = self.CATEGORY_WEIGHTS.get(category, 50.0)

        # 2. Asset Criticality Score (30% weight)
        asset_score = self.ASSET_WEIGHTS.get(asset_criticality, 50.0)

        # 3. Confidence Score (20% weight)
        clamped_confidence = max(0.0, min(100.0, float(confidence)))

        # 4. Volume / Context Score (15% weight)
        # Logarithmic scaling based on event count: 1 event = 30, 10 events = 65, 50+ events = 95
        vol_base = min(100.0, 20.0 + (math.log10(max(1, event_count)) * 45.0))
        if is_off_hours:
            vol_base = min(100.0, vol_base + 15.0)

        # If Benign/False Positive, override multipliers to keep risk score minimal
        if category == "Benign/False Positive":
            final_score = int(round(cat_base * 0.8))
            explanation = (
                f"Benign/False Positive activity verified. Score heavily dampened: "
                f"Base ({cat_base:.0f}) -> Final ({final_score})."
            )
        else:
            weighted_calc = (
                (cat_base * 0.35) +
                (asset_score * 0.30) +
                (clamped_confidence * 0.20) +
                (vol_base * 0.15)
            )
            final_score = max(0, min(100, int(round(weighted_calc))))
            explanation = (
                f"Risk = (Category: {cat_base:.0f} × 35%) + (Asset: {asset_score:.0f} × 30%) + "
                f"(Confidence: {clamped_confidence:.0f}% × 20%) + (Volume: {vol_base:.0f} × 15%) = {final_score}/100"
            )

        return ScoreBreakdown(
            category_score=round(cat_base, 1),
            asset_score=round(asset_score, 1),
            confidence_score=round(clamped_confidence, 1),
            volume_score=round(vol_base, 1),
            formula_explanation=explanation,
            final_score=final_score
        )

def derive_severity(score: int, category: str) -> Severity:
    if category == "Benign/False Positive":
        return Severity.INFO
    if score >= 85:
        return Severity.CRITICAL
    elif score >= 65:
        return Severity.HIGH
    elif score >= 40:
        return Severity.MEDIUM
    elif score >= 15:
        return Severity.LOW
    else:
        return Severity.INFO
