import json
import httpx
from typing import Dict, Any, List
from app.llm.base import LLMProvider
from app.llm.rule_based import RuleBasedProvider
from app.config import settings

class GeminiProvider(LLMProvider):
    """Optional Gemini provider that calls Google Generative Language API, with automatic fallback to RuleBasedProvider."""

    def __init__(self, api_key: str = ""):
        self.api_key = api_key or settings.gemini_api_key
        self.fallback = RuleBasedProvider()

    def classify_threat(
        self,
        events: List[Dict[str, Any]],
        iocs: Dict[str, Any],
        patterns: List[str]
    ) -> Dict[str, Any]:
        if not self.api_key:
            return self.fallback.classify_threat(events, iocs, patterns)

        prompt = (
            "You are a Senior Cyber Threat Intelligence Analyst. Analyze the following security events, "
            "indicators of compromise, and detected telemetry patterns. Classify the threat into EXACTLY ONE "
            "of these categories: ['Brute Force', 'Phishing', 'Malware', 'Privilege Escalation', "
            "'Data Exfiltration', 'Recon/Port Scan', 'Benign/False Positive'].\n"
            f"Events: {json.dumps(events[:10])}\n"
            f"IOCs: {json.dumps(iocs)}\n"
            f"Detected Patterns: {json.dumps(patterns)}\n\n"
            "Respond in JSON format with keys: 'category' (string), 'confidence' (float 0-100), and 'reasoning' (string)."
        )

        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.api_key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}
            }
            with httpx.Client(timeout=10.0) as client:
                res = client.post(url, json=payload)
                if res.status_code == 200:
                    data = res.json()
                    content = data["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = json.loads(content)
                    return {
                        "category": parsed.get("category", "Malware"),
                        "confidence": float(parsed.get("confidence", 85.0)),
                        "reasoning": parsed.get("reasoning", "Classified by Gemini LLM provider."),
                        "is_fallback": False
                    }
                else:
                    # Non-200 -> Fallback
                    res_fallback = self.fallback.classify_threat(events, iocs, patterns)
                    res_fallback["is_fallback"] = True
                    return res_fallback
        except Exception:
            # Any network/timeout/parse error -> Automatic fallback
            res_fallback = self.fallback.classify_threat(events, iocs, patterns)
            res_fallback["is_fallback"] = True
            return res_fallback

    def enrich_report(
        self,
        category: str,
        events: List[Dict[str, Any]],
        affected_assets: List[Dict[str, Any]],
        evidence: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        # Always safe to delegate to rule-based or enhance
        return self.fallback.enrich_report(category, events, affected_assets, evidence)
