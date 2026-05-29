from __future__ import annotations

from typing import Any

import requests


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "gemma4:31b-cloud", fallback_models: list[str] = None, timeout_seconds: int = 300):
        self.base_url = base_url
        self.model = model
        self.fallback_models = fallback_models or ["llama3.2:3b", "gemma4:e2b", "mistral:latest"]
        self.timeout_seconds = timeout_seconds
        print(f"OllamaClient initialized with model: {self.model}, fallbacks: {self.fallback_models}, timeout: {self.timeout_seconds}s")

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        return self.chat(messages, temperature)

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        # Try different endpoints based on Ollama version
        endpoints_to_try = ["/api/chat", "/api/generate"]
        last_exception = None
        
        for endpoint in endpoints_to_try:
            url = f"{self.base_url}{endpoint}"
            models_to_try = [self.model] + self.fallback_models
            
            for model_name in models_to_try:
                try:
                    if endpoint == "/api/chat":
                        payload: dict[str, Any] = {
                            "model": model_name,
                            "messages": messages,
                            "stream": False,
                            "options": {"temperature": temperature},
                        }
                    else:  # /api/generate fallback (concatenates messages)
                        prompt = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in messages])
                        payload: dict[str, Any] = {
                            "model": model_name,
                            "prompt": prompt,
                            "stream": False,
                            "options": {"temperature": temperature},
                        }
                    
                    resp = requests.post(url, json=payload, timeout=self.timeout_seconds)
                    resp.raise_for_status()
                    data = resp.json()
                    
                    if endpoint == "/api/chat":
                        content = data.get("message", {}).get("content", "").strip()
                    else:
                        content = data.get("response", "").strip()
                        
                    if content:
                        print(f"Successfully used endpoint {endpoint} with model {model_name}")
                        return content
                except requests.exceptions.RequestException as e:
                    error_msg = str(e)
                    if hasattr(e, 'response') and e.response is not None:
                        try:
                            error_json = e.response.json()
                            if "error" in error_json:
                                error_msg = error_json["error"]
                        except Exception:
                            error_msg = e.response.text or str(e)
                    
                    print(f"Endpoint {endpoint} failed with model {model_name}: {error_msg}")
                    last_exception = Exception(error_msg)
                    
                    # If it's a 404 on the endpoint itself, try next endpoint
                    if hasattr(e, 'response') and e.response is not None and e.response.status_code == 404:
                        break
                    continue
                    
        if last_exception:
            print(f"All endpoints and models failed. Last error: {last_exception}")
            raise last_exception
        raise RuntimeError("Failed to generate response: No endpoints or models succeeded.")

    def embeddings(self, prompt: str, model: str = None) -> list[float]:
        """Generates vector embeddings for a given prompt."""
        url = f"{self.base_url}/api/embeddings"
        payload = {
            "model": model or self.model,
            "prompt": prompt
        }
        try:
            resp = requests.post(url, json=payload, timeout=self.timeout_seconds)
            resp.raise_for_status()
            return resp.json().get("embedding", [])
        except Exception as e:
            print(f"Failed to generate embeddings: {e}")
            return []
