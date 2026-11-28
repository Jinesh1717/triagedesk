from app.llm.base import LLMProvider
from app.llm.rule_based import RuleBasedProvider
from app.llm.gemini import GeminiProvider
from app.config import settings

def get_llm_provider() -> LLMProvider:
    if settings.gemini_api_key:
        return GeminiProvider(settings.gemini_api_key)
    return RuleBasedProvider()

__all__ = ["LLMProvider", "RuleBasedProvider", "GeminiProvider", "get_llm_provider"]
