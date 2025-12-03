from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.db import models
from app.db.session import get_db
from app.schemas.cart import CartItemRequest, CartRead, CartItemRead
from app.schemas.order import OrderRead
from app.services import ecommerce

router = APIRouter(prefix="/cart", tags=["cart"])


def _build_cart_response(items: list[models.CartItem]) -> CartRead:
    total = sum(float(item.product.price) * item.quantity for item in items if item.product)
    return CartRead(
        items=[CartItemRead.model_validate(item) for item in items],
        total=total,
    )


@router.get("/", response_model=CartRead)
async def get_cart(
    session: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> CartRead:
    items = await ecommerce.list_cart(session, current_user.id)
    return _build_cart_response(items)


@router.post("/", response_model=CartRead, status_code=status.HTTP_201_CREATED)
async def add_item(
    payload: CartItemRequest,
    session: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> CartRead:
    product = await ecommerce.get_product(session, payload.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    await ecommerce.add_to_cart(session, current_user.id, payload.product_id, payload.quantity)
    items = await ecommerce.list_cart(session, current_user.id)
    return _build_cart_response(items)


@router.post("/checkout", response_model=OrderRead)
async def checkout(
    session: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> OrderRead:
    order = await ecommerce.create_order_from_cart(session, current_user.id)
    if not order:
        raise HTTPException(status_code=400, detail="Cart is empty")
    return OrderRead.model_validate(order)

