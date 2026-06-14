from openai import AsyncOpenAI
from openai.types.chat import ChatCompletion
from config.settings import settings


class VLLMClient:
    """Async client for vLLM's OpenAI-compatible inference API.

    Start the server with:
        python -m vllm.entrypoints.openai.api_server \
            --model mistralai/Mistral-7B-Instruct-v0.3 \
            --enable-auto-tool-choice \
            --tool-call-parser mistral
    """

    def __init__(self):
        self._client = AsyncOpenAI(
            base_url=settings.vllm_base_url,
            api_key=settings.vllm_api_key,
        )
        self.model = settings.vllm_model

    async def chat_with_tools(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> ChatCompletion:
        """Single-turn chat completion with optional tool/function calling."""
        kwargs: dict = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        return await self._client.chat.completions.create(**kwargs)

    async def chat(
        self,
        messages: list[dict],
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> str:
        """Convenience wrapper — returns the message content string."""
        response = await self.chat_with_tools(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""
