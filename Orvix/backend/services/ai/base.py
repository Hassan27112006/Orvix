"""
Base AI Service — Abstract interface for AI providers.

This allows swapping between AI APIs like Gemini, OpenAI, etc.
"""
from abc import ABC, abstractmethod
from typing import Optional


class BaseAIProvider(ABC):
    """Abstract base class for AI generation providers."""

    @abstractmethod
    async def generate_json(
        self,
        prompt: str,
        system_prompt: str = "",
    ) -> dict:
        """Generate a structured JSON response from a prompt."""
        ...

    @abstractmethod
    async def generate_text(
        self,
        prompt: str,
        system_prompt: str = "",
    ) -> str:
        """Generate a plain-text response from a prompt."""
        ...

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the AI provider is available."""
        ...
