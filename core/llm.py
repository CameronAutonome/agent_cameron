# core/llm.py
"""
Central LLM Caller for Ollama (Cloud or Local)
"""

import aiohttp
import asyncio
from typing import Dict, Any, Optional

class LLMCaller:
    def __init__(self, base_url: str = "http://127.0.0.1:11434"):
        self.base_url = base_url.rstrip("/")
        self.session = None

    async def ensure_session(self):
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120))

    async def generate(
        self,
        prompt: str,
        model: str = "gemma4:31b-cloud",
        temperature: float = 0.35,
        max_tokens: int = 8192,
    ) -> str:
        """Send prompt to Ollama and return response"""
        await self.ensure_session()

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }

        try:
            async with self.session.post(f"{self.base_url}/api/generate", json=payload) as resp:
                if resp.status != 200:
                    error = await resp.text()
                    return f"[LLM ERROR {resp.status}] {error[:200]}"

                data = await resp.json()
                return data.get("response", "[Empty response from Ollama]")

        except asyncio.TimeoutError:
            return "[ERROR] LLM request timed out"
        except Exception as e:
            return f"[ERROR] LLM call failed: {str(e)}"

    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()


# Global singleton
llm = LLMCaller()
