from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.db import models
from app.db.session import get_db
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate
from app.services import ecommerce

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[ProductRead])
async def list_products(
    session: AsyncSession = Depends(get_db),
) -> list[ProductRead]:
    products = await ecommerce.list_products(session)
    return [ProductRead.model_validate(product) for product in products]


@router.post("/", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate,
    session: AsyncSession = Depends(get_db),
    _: models.User = Depends(deps.get_current_active_user),
) -> ProductRead:
    product = await ecommerce.create_product(
        session,
        name=payload.name,
        description=payload.description,
        price=payload.price,
        quantity=payload.quantity,
        threshold=payload.threshold,
    )
    return ProductRead.model_validate(product)


@router.get("/{product_id}", response_model=ProductRead)
async def get_product(
    product_id: int,
    session: AsyncSession = Depends(get_db),
) -> ProductRead:
    product = await ecommerce.get_product(session, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductRead.model_validate(product)


@router.patch("/{product_id}", response_model=ProductRead)
async def update_product(
    product_id: int,
    payload: ProductUpdate,
    session: AsyncSession = Depends(get_db),
    _: models.User = Depends(deps.get_current_active_user),
) -> ProductRead:
    product = await ecommerce.get_product(session, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    updated = await ecommerce.update_product(session, product, **payload.model_dump(exclude_unset=True))
    return ProductRead.model_validate(updated)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    session: AsyncSession = Depends(get_db),
    _: models.User = Depends(deps.get_current_active_user),
) -> None:
    product = await ecommerce.get_product(session, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    await ecommerce.delete_product(session, product_id)

