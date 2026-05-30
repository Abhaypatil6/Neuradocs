import asyncio

from groq import Groq

from src.core.config import Settings
from src.core.llm.prompt_builder import build_messages
from src.models.schemas import RetrievedChunk
from src.utils.retry import retryable


class GroqClient:
    def __init__(self, settings: Settings) -> None:
        if not settings.groq_api_key:
            raise ValueError("Groq API key is required")
        self.settings = settings
        self.client = Groq(api_key=settings.groq_api_key)

    @retryable()
    async def answer(self, question: str, chunks: list[RetrievedChunk]) -> str:
        messages = build_messages(question=question, chunks=chunks)
        completion = await asyncio.to_thread(
            self.client.chat.completions.create,
            model=self.settings.groq_model,
            messages=messages,
            temperature=0.2,
            max_completion_tokens=1024,
        )
        return completion.choices[0].message.content or (
            "The answer could not be generated from the retrieved context."
        )
