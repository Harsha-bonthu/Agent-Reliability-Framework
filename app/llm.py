from __future__ import annotations

import asyncio
import os
from typing import List

import httpx


class LLMClient:
    def __init__(self, temperature: float = 0.0, max_tokens: int = 256) -> None:
        self.temperature = temperature
        self.max_tokens = max_tokens

    async def generate(self, prompt: str, context: List[str]) -> str:
        raise NotImplementedError


class MockLLMClient(LLMClient):
    async def generate(self, prompt: str, context: List[str]) -> str:
        condensed_context = " ".join(context[:2]) if context else ""
        base = f"Based on provided context: {condensed_context}" if condensed_context else "Operating on general knowledge."
        candidate = f"{base} Answer: {prompt.strip()[: self.max_tokens]}"
        await asyncio.sleep(0)
        return candidate[: self.max_tokens]


class OpenAILLMClient(LLMClient):
    def __init__(self, api_key: str, model: str, temperature: float = 0.0, max_tokens: int = 256) -> None:
        super().__init__(temperature=temperature, max_tokens=max_tokens)
        self.api_key = api_key
        self.model = model

    async def generate(self, prompt: str, context: List[str]) -> str:
        system_prompt = (
            "You are a precise assistant. Ground responses in the provided context."
            " If the answer isn't in context, say you don't know briefly."
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Context: {'\n'.join(context)}\n\nQuestion: {prompt}"},
        ]
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            return content[: self.max_tokens]


def get_llm_client_from_env(temperature: float = 0.2, max_tokens: int = 256) -> LLMClient:
    provider = os.getenv("LLM_PROVIDER", os.getenv("llm_provider", "mock")).lower()
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        if not api_key:
            return MockLLMClient(temperature=temperature, max_tokens=max_tokens)
        return OpenAILLMClient(api_key=api_key, model=model, temperature=temperature, max_tokens=max_tokens)
    return MockLLMClient(temperature=temperature, max_tokens=max_tokens)
