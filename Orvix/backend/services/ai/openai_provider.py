import json
import logging
from openai import AsyncOpenAI
from config import settings
from .base import BaseAIProvider

logger = logging.getLogger(__name__)

class OpenAIProvider(BaseAIProvider):
    def __init__(self):
        try:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = "gpt-4o"
            self.enabled = bool(settings.OPENAI_API_KEY)
        except Exception as e:
            logger.error(f"Failed to initialize OpenAIProvider: {e}")
            self.enabled = False

    async def generate_json(self, prompt: str, system_prompt: str = "") -> dict:
        if not self.enabled:
            return {"error": "OpenAI provider not enabled"}
            
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                response_format={ "type": "json_object" }
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"OpenAI JSON error: {e}")
            return {"error": str(e)}

    async def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        if not self.enabled:
            return "OpenAI provider not enabled."
            
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI text error: {e}")
            return f"Error: {e}"

    async def health_check(self) -> bool:
        return self.enabled
