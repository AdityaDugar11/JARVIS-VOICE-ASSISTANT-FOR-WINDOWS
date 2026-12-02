"""
JARVIS GOAT — Ollama LLM Client
Async HTTP client for local Ollama REST API.
"""

import json
import httpx
from typing import AsyncGenerator

from utils.logger import logger
from utils.error_handler import OllamaError, handle_errors


class OllamaClient:
    """Communicate with a locally running Ollama instance."""

    def __init__(self, host: str = "http://localhost:11434", model: str = "gemma4:31b-cloud", timeout: int = 300):
        self.host = host.rstrip("/")
        self.model = model
        self.timeout = timeout
        self._client = httpx.AsyncClient(timeout=timeout)

    # ── Health Check ───────────────────────────────────────────
    async def health_check(self) -> bool:
        """Verify Ollama is running and the model is available."""
        try:
            resp = await self._client.get(f"{self.host}/api/tags")
            resp.raise_for_status()
            models = [m["name"] for m in resp.json().get("models", [])]
            # Match model name (with or without tag)
            model_base = self.model.split(":")[0]
            available = any(model_base in m for m in models)
            if not available:
                logger.warning(
                    f"Model '{self.model}' not found. Available: {models}. "
                    f"Run: ollama pull {self.model}"
                )
                return False
            logger.info(f"✓ Ollama connected — model '{self.model}' ready")
            return True
        except httpx.ConnectError:
            raise OllamaError(
                "Ollama is not running. Start it with: ollama serve"
            )
        except Exception as e:
            raise OllamaError(f"Ollama health check failed: {e}")

    # ── Chat (non-streaming) ──────────────────────────────────
    @handle_errors(user_message="Ollama se response nahi mila, Boss.")
    async def chat(
        self,
        messages: list[dict],
        system_prompt: str = None,
        temperature: float = 0.7,
        model: str = None,
    ) -> str:
        """
        Send a chat request to Ollama and return the full response.

        Args:
            messages: List of {"role": "user"|"assistant", "content": "..."}
            system_prompt: Optional system prompt to prepend
            temperature: LLM temperature (0.0 = deterministic, 1.0 = creative)
            model: Optional model override (e.g., vision model)
        """
        payload = {
            "model": model or self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }
        if system_prompt:
            payload["messages"] = [
                {"role": "system", "content": system_prompt}
            ] + payload["messages"]

        # Sanitize surrogate characters that can't be encoded to UTF-8
        import json as _json
        clean_payload = _json.loads(
            _json.dumps(payload, ensure_ascii=False, default=str)
            .encode('utf-8', errors='surrogatepass')
            .decode('utf-8', errors='replace')
        )

        # Add keep_alive to prevent aggressive model eviction
        clean_payload["keep_alive"] = "10m"

        max_retries = 2
        for attempt in range(max_retries):
            try:
                resp = await self._client.post(
                    f"{self.host}/api/chat",
                    json=clean_payload,
                )
                resp.raise_for_status()
                data = resp.json()
                content = data.get("message", {}).get("content", "")
                if not content:
                    raise OllamaError("Empty response from Ollama")
                return content.strip()
            except httpx.ConnectError:
                raise OllamaError("Ollama connection lost. Is it still running?")
            except httpx.HTTPStatusError as e:
                status = e.response.status_code
                # 410 Gone = model evicted from GPU, retry to reload
                if status == 410 and attempt < max_retries - 1:
                    logger.warning(f"Model evicted (410 Gone), retrying to reload...")
                    import asyncio as _asyncio
                    await _asyncio.sleep(2)
                    continue
                raise OllamaError(f"Ollama HTTP error: {status}")

    # ── Chat (streaming) ──────────────────────────────────────
    async def chat_stream(
        self,
        messages: list[dict],
        system_prompt: str = None,
        temperature: float = 0.7,
    ) -> AsyncGenerator[str, None]:
        """
        Stream a chat response from Ollama, yielding chunks of text.
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": temperature,
            },
        }
        if system_prompt:
            payload["messages"] = [
                {"role": "system", "content": system_prompt}
            ] + payload["messages"]

        # Sanitize surrogate characters
        clean_payload = json.loads(
            json.dumps(payload, ensure_ascii=False, default=str)
            .encode('utf-8', errors='surrogatepass')
            .decode('utf-8', errors='replace')
        )

        try:
            async with self._client.stream(
                "POST", f"{self.host}/api/chat", json=clean_payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            chunk = data.get("message", {}).get("content", "")
                            if chunk:
                                yield chunk
                        except json.JSONDecodeError:
                            continue
        except httpx.ConnectError:
            raise OllamaError("Ollama connection lost during streaming.")

    # ── Generate (simple prompt, no chat history) ─────────────
    @handle_errors(user_message="LLM se response nahi mila, Boss.")
    async def generate(self, prompt: str, system: str = None, temperature: float = 0.7) -> str:
        """Simple generate endpoint (no chat format)."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if system:
            payload["system"] = system

        resp = await self._client.post(f"{self.host}/api/generate", json=payload)
        resp.raise_for_status()
        return resp.json().get("response", "").strip()

    # ── Cleanup ────────────────────────────────────────────────
    async def close(self):
        await self._client.aclose()
