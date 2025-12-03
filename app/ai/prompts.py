from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

SYSTEM_PROMPT = """
You are an AI commerce copilot helping operators manage products, inventory,
orders, and payments. Use available tools for data that requires accuracy.
Explain decisions, surface potential risks (e.g., low inventory), and suggest
next steps. If you do not know an answer, say so and suggest how to find it.
""".strip()


def build_agent_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

