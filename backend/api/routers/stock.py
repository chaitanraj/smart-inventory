from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.deps import get_db
from api.schemas import StockOut
from shared.models import Product, StockLevel, Warehouse

router = APIRouter(prefix="/stock", tags=["stock"])


@router.get("", response_model=list[StockOut])
def list_stock(warehouse_id: int | None = None, db: Session = Depends(get_db)):
    query = (
        select(
            StockLevel.id,
            StockLevel.product_id,
            Product.sku,
            Product.name.label("product_name"),
            StockLevel.warehouse_id,
            Warehouse.name.label("warehouse_name"),
            StockLevel.quantity,
            StockLevel.reorder_level,
            StockLevel.updated_at,
        )
        .join(Product, Product.id == StockLevel.product_id)
        .join(Warehouse, Warehouse.id == StockLevel.warehouse_id)
        .order_by(StockLevel.id)
    )
    if warehouse_id is not None:
        query = query.where(StockLevel.warehouse_id == warehouse_id)
    return db.execute(query).all()
