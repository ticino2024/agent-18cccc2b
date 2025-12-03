from decimal import Decimal
from typing import List, Optional

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db import models


async def list_products(session: AsyncSession) -> List[models.Product]:
    result = await session.execute(
        select(models.Product).options(selectinload(models.Product.inventory))
    )
    return result.scalars().all()


async def get_product(session: AsyncSession, product_id: int) -> Optional[models.Product]:
    result = await session.execute(
        select(models.Product)
        .where(models.Product.id == product_id)
        .options(selectinload(models.Product.inventory))
    )
    return result.scalar_one_or_none()


async def create_product(
    session: AsyncSession,
    *,
    name: str,
    description: Optional[str],
    price: Decimal,
    quantity: int,
    threshold: int,
) -> models.Product:
    product = models.Product(name=name, description=description, price=price)
    session.add(product)
    await session.flush()
    inventory = models.Inventory(
        product_id=product.id, quantity=quantity, threshold=threshold
    )
    session.add(inventory)
    await session.commit()
    await session.refresh(product, attribute_names=["inventory"])
    return product


async def update_product(
    session: AsyncSession,
    product: models.Product,
    *,
    name: Optional[str] = None,
    description: Optional[str] = None,
    price: Optional[Decimal] = None,
    quantity: Optional[int] = None,
    threshold: Optional[int] = None,
) -> models.Product:
    if name:
        product.name = name
    if description is not None:
        product.description = description
    if price:
        product.price = price
    if quantity is not None and product.inventory:
        product.inventory.quantity = quantity
    if threshold is not None and product.inventory:
        product.inventory.threshold = threshold

    await session.commit()
    await session.refresh(product, attribute_names=["inventory"])
    return product


async def delete_product(session: AsyncSession, product_id: int) -> None:
    await session.execute(delete(models.Product).where(models.Product.id == product_id))
    await session.commit()


async def add_to_cart(
    session: AsyncSession, user_id: int, product_id: int, quantity: int
) -> models.CartItem:
    cart_item = await session.scalar(
        select(models.CartItem).where(
            models.CartItem.user_id == user_id,
            models.CartItem.product_id == product_id,
        )
    )
    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = models.CartItem(
            user_id=user_id, product_id=product_id, quantity=quantity
        )
        session.add(cart_item)
    await session.commit()
    await session.refresh(cart_item)
    return cart_item


async def list_cart(session: AsyncSession, user_id: int) -> List[models.CartItem]:
    result = await session.execute(
        select(models.CartItem)
        .where(models.CartItem.user_id == user_id)
        .options(selectinload(models.CartItem.product))
    )
    return result.scalars().all()


async def clear_cart(session: AsyncSession, user_id: int) -> None:
    await session.execute(
        delete(models.CartItem).where(models.CartItem.user_id == user_id)
    )
    await session.commit()


async def create_order_from_cart(
    session: AsyncSession, user_id: int
) -> Optional[models.Order]:
    cart_items = await list_cart(session, user_id)
    if not cart_items:
        return None
    order = models.Order(user_id=user_id, status="pending")
    session.add(order)
    await session.flush()
    total = Decimal("0.00")
    for item in cart_items:
        unit_price = Decimal(item.product.price)
        total += unit_price * item.quantity
        order_item = models.OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=unit_price,
        )
        session.add(order_item)
        if item.product.inventory:
            item.product.inventory.quantity = max(
                0, item.product.inventory.quantity - item.quantity
            )
    order.total_amount = total
    await clear_cart(session, user_id)
    await session.commit()
    await session.refresh(order)
    return order


async def mark_order_paid(session: AsyncSession, order: models.Order, reference: str) -> models.Payment:
    payment = models.Payment(
        order_id=order.id,
        provider="mock",
        reference=reference,
        amount=order.total_amount,
        status="paid",
    )
    order.status = "paid"
    session.add(payment)
    await session.commit()
    await session.refresh(order)
    return payment


async def get_orders(session: AsyncSession, user_id: int) -> List[models.Order]:
    result = await session.execute(
        select(models.Order)
        .where(models.Order.user_id == user_id)
        .options(selectinload(models.Order.items))
    )
    return result.scalars().all()

