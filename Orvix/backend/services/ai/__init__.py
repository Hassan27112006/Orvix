"""AI Service Layer — Clean abstraction over LLM Providers."""
from .base import BaseAIProvider
from .gemini_provider import GeminiProvider
from .openai_provider import OpenAIProvider

def get_ai_provider(is_premium: bool) -> BaseAIProvider:
    if is_premium:
        return OpenAIProvider()
    return GeminiProvider()
