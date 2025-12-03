from collections import defaultdict
from typing import Dict

from langchain.memory import ConversationBufferMemory


class ConversationStateManager:
    """Lightweight in-memory conversation store keyed by user identifier."""

    def __init__(self) -> None:
        self._store: Dict[str, ConversationBufferMemory] = {}

    def get_memory(self, user_id: str) -> ConversationBufferMemory:
        if user_id not in self._store:
            self._store[user_id] = ConversationBufferMemory(
                memory_key="chat_history", return_messages=True
            )
        return self._store[user_id]


conversation_state = ConversationStateManager()

