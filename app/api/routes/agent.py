from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.db import models
from app.db.session import get_db
from app.schemas.agent import AgentQuery, AgentResponse
from app.ai.agent import run_agent, stream_agent

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/query", response_model=AgentResponse)
async def query_agent(
    payload: AgentQuery,
    session: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> AgentResponse:
    user_id = payload.user_id or str(current_user.id)
    response = await run_agent(session=session, user_id=user_id, message=payload.message)
    return AgentResponse(user_id=user_id, response=response)


@router.post("/stream")
async def stream_agent_response(
    payload: AgentQuery,
    session: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> StreamingResponse:
    user_id = payload.user_id or str(current_user.id)

    async def iterator():
        async for chunk in stream_agent(
            session=session, user_id=user_id, message=payload.message
        ):
            yield chunk

    return StreamingResponse(iterator(), media_type="text/plain")

