from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, get_password_hash, verify_password
from app.db import models


async def get_user_by_email(session: AsyncSession, email: str) -> Optional[models.User]:
    result = await session.execute(select(models.User).where(models.User.email == email))
    return result.scalar_one_or_none()


async def create_user(
    session: AsyncSession, email: str, password: str, full_name: Optional[str] = None
) -> models.User:
    user = models.User(
        email=email,
        full_name=full_name,
        hashed_password=get_password_hash(password),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def authenticate_user(
    session: AsyncSession, email: str, password: str
) -> Optional[models.User]:
    user = await get_user_by_email(session, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


def issue_token(user: models.User) -> str:
    return create_access_token({"sub": str(user.id), "email": user.email})

