from typing import List, Optional

from pydantic import BaseModel, Field


class AgentMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant|system)$")
    content: str


class AgentQuery(BaseModel):
    user_id: str
    message: str
    history: Optional[List[AgentMessage]] = None


class AgentResponse(BaseModel):
    user_id: str
    response: str

