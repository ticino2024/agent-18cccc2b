import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.db import models
from app.db.session import get_db
from app.schemas.order import OrderRead
from app.services import ecommerce

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=list[OrderRead])
async def list_orders(
    session: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> list[OrderRead]:
    orders = await ecommerce.get_orders(session, current_user.id)
    return [OrderRead.model_validate(order) for order in orders]


@router.post("/{order_id}/pay", response_model=OrderRead)
async def pay_order(
    order_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> OrderRead:
    order = await session.get(models.Order, order_id)
    if not order or order.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status == "paid":
        return OrderRead.model_validate(order)
    reference = uuid.uuid4().hex
    await ecommerce.mark_order_paid(session, order, reference)
    await session.refresh(order)
    return OrderRead.model_validate(order)

