import json
import logging
from google import genai
import asyncio
from config import settings
from .base import BaseAIProvider

logger = logging.getLogger(__name__)

class GeminiProvider(BaseAIProvider):
    def __init__(self):
        try:
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
            self.model_name = "gemini-2.5-flash"
            self.enabled = bool(settings.GEMINI_API_KEY)
        except Exception as e:
            logger.error(f"Failed to initialize GeminiProvider: {e}")
            self.enabled = False

    async def generate_json(self, prompt: str, system_prompt: str = "") -> dict:
        if not self.enabled:
            return {"error": "Gemini API key not configured. Please add GEMINI_API_KEY to backend/.env and restart the backend."}
            
        full_prompt = f"{system_prompt}\n\n{prompt}\n\nPlease strictly output JSON."
        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=self.model_name,
                contents=full_prompt
            )
            # Find JSON block
            text = response.text
            
            # Simple json parse (often it's wrapped in ```json)
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            return json.loads(text)
        except Exception as e:
            logger.error(f"Gemini API JSON error: {e}")
            return {"error": str(e)}

    async def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        if not self.enabled:
            return "Gemini provider not enabled."
            
        full_prompt = f"{system_prompt}\n\n{prompt}"
        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=self.model_name,
                contents=full_prompt
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini API text error: {e}")
            return f"Error: {e}"

    async def health_check(self) -> bool:
        return self.enabled
