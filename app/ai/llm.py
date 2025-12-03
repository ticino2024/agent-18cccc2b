from __future__ import annotations

from typing import Iterable, List, Optional

from langchain_anthropic import ChatAnthropic
from langchain_core.callbacks import Callbacks
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult
from langchain_openai import ChatOpenAI

from app.core.config import get_settings


class FakeStreamingChatModel(BaseChatModel):
    """Deterministic lightweight chat model used for tests and offline runs."""

    prefix: str = "Simulated response:"

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Callbacks] = None,
        **kwargs,
    ) -> ChatResult:
        content = self._render_content(messages)
        ai_message = AIMessage(content=content)
        return ChatResult(generations=[ChatGeneration(message=ai_message)])

    def _stream(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Callbacks] = None,
        **kwargs,
    ) -> Iterable[ChatGenerationChunk]:
        content = self._render_content(messages)
        for token in content.split():
            yield ChatGenerationChunk(message=AIMessageChunk(content=f"{token} "))

    def _render_content(self, messages: List[BaseMessage]) -> str:
        last_user = next(
            (m.content for m in reversed(messages) if m.type == "human"), ""
        )
        return f"{self.prefix} {last_user}".strip()

    @property
    def _llm_type(self) -> str:
        return "fake-stream"


def get_chat_model(
    *, streaming: bool, callbacks: Optional[Callbacks] = None
) -> BaseChatModel:
    settings = get_settings()
    if settings.enable_fake_llm:
        return FakeStreamingChatModel()
    if settings.llm_provider == "anthropic":
        return ChatAnthropic(
            model=settings.llm_model,
            streaming=streaming,
            callbacks=callbacks,
            temperature=0.2,
        )
    return ChatOpenAI(
        model=settings.llm_model,
        streaming=streaming,
        callbacks=callbacks,
        temperature=0.2,
    )

