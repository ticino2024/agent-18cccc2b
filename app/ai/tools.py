from __future__ import annotations

import asyncio
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from langchain_core.tools import tool

from app.db import models
from app.ai.vectorstore import get_vectorstore


class ProductSearchInput(BaseModel):
    query: str


class InventoryInput(BaseModel):
    product_id: int


class OrderStatusInput(BaseModel):
    order_id: int


def build_agent_tools(session: AsyncSession):
    retriever = get_vectorstore().as_retriever(search_kwargs={"k": 4})

    @tool("search_products", args_schema=ProductSearchInput, return_direct=False)
    async def search_products(inputs: ProductSearchInput) -> str:
        """Search catalog products by name fragment and include inventory summary."""
        stmt = (
            select(models.Product)
            .where(models.Product.name.ilike(f"%{inputs.query}%"))
            .options(selectinload(models.Product.inventory))
            .limit(5)
        )
        result = await session.execute(stmt)
        products = result.scalars().all()
        if not products:
            return "No matching products were found."
        lines = []
        for product in products:
            inventory = (
                f"{product.inventory.quantity} in stock"
                if product.inventory
                else "inventory unknown"
            )
            lines.append(
                f"{product.id}: {product.name} - ${product.price} ({inventory})"
            )
        return "\n".join(lines)

    @tool("inventory_status", args_schema=InventoryInput)
    async def inventory_status(inputs: InventoryInput) -> str:
        """Return inventory status for a specific product id."""
        product = await session.scalar(
            select(models.Product)
                .where(models.Product.id == inputs.product_id)
                .options(selectinload(models.Product.inventory))
        )
        if not product:
            return "Product not found."
        if not product.inventory:
            return f"{product.name} has no inventory record."
        return (
            f"{product.name}: {product.inventory.quantity} units in stock "
            f"(threshold {product.inventory.threshold})."
        )

    @tool("order_status", args_schema=OrderStatusInput)
    async def order_status(inputs: OrderStatusInput) -> str:
        """Summarize order status, total amount, and items."""
        order = await session.scalar(
            select(models.Order)
            .where(models.Order.id == inputs.order_id)
            .options(selectinload(models.Order.items))
        )
        if not order:
            return "Order not found."
        items = ", ".join(
            f"{item.product_id} x{item.quantity}" for item in order.items
        )
        return (
            f"Order {order.id} is {order.status} totalling ${order.total_amount}. "
            f"Items: {items or 'none'}."
        )

    @tool("knowledge_base_lookup")
    async def knowledge_base_lookup(query: str) -> str:
        """Retrieve operational policies from the knowledge base using semantic search."""
        docs = await asyncio.to_thread(retriever.invoke, query)
        if not docs:
            return "No relevant knowledge base entries."
        return "\n\n".join(doc.page_content for doc in docs)

    return [
        search_products,
        inventory_status,
        order_status,
        knowledge_base_lookup,
    ]

