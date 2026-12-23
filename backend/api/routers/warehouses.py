from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.deps import get_db
from api.schemas import WarehouseIn, WarehouseOut
from shared.models import Product, StockLevel, Warehouse

router = APIRouter(prefix="/warehouses", tags=["warehouses"])


@router.get("", response_model=list[WarehouseOut])
def list_warehouses(db: Session = Depends(get_db)):
    return db.scalars(select(Warehouse).order_by(Warehouse.id)).all()


@router.post("", response_model=WarehouseOut, status_code=201)
def create_warehouse(body: WarehouseIn, db: Session = Depends(get_db)):
    warehouse = Warehouse(name=body.name, city=body.city)
    db.add(warehouse)
    db.flush()
    db.add_all([
        StockLevel(product_id=product_id, warehouse_id=warehouse.id, quantity=0, reorder_level=10)
        for product_id in db.scalars(select(Product.id))
    ])
    db.commit()
    db.refresh(warehouse)
    return warehouse
