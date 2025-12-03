from __future__ import annotations

import asyncio
from typing import AsyncIterator

from langchain.agents import AgentType, initialize_agent
from langchain.agents.agent import AgentExecutor
from langchain.callbacks.streaming_aiter import AsyncIteratorCallbackHandler

from app.ai.llm import get_chat_model
from app.ai.memory import conversation_state
from app.ai.prompts import build_agent_prompt
from app.ai.tools import build_agent_tools


async def _build_executor(session, streaming: bool, callbacks=None) -> AgentExecutor:
    tools = build_agent_tools(session)
    llm = get_chat_model(streaming=streaming, callbacks=callbacks)
    agent_executor = initialize_agent(
        tools=tools,
        llm=llm,
        agent=AgentType.OPENAI_FUNCTIONS,
        verbose=False,
        handle_parsing_errors=True,
    )
    return agent_executor


async def run_agent(*, session, user_id: str, message: str) -> str:
    memory = conversation_state.get_memory(user_id)
    executor = await _build_executor(session, streaming=False)
    memory_variables = memory.load_memory_variables({})
    result = await executor.ainvoke({"input": message, **memory_variables})
    output = result.get("output", "")
    memory.save_context({"input": message}, {"output": output})
    return output


async def stream_agent(*, session, user_id: str, message: str) -> AsyncIterator[str]:
    handler = AsyncIteratorCallbackHandler()
    executor = await _build_executor(session, streaming=True, callbacks=[handler])
    memory = conversation_state.get_memory(user_id)
    memory_variables = memory.load_memory_variables({})

    async def runner():
        try:
            result = await executor.ainvoke(
                {"input": message, **memory_variables},
                config={"callbacks": [handler]},
            )
            memory.save_context({"input": message}, {"output": result.get("output", "")})
        finally:
            await handler.aclose()

    task = asyncio.create_task(runner())
    async for token in handler.aiter():
        yield token
    await task

