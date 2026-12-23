from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.deps import get_db
from api.schemas import WarehouseIn, WarehouseOut
from shared.models import Warehouse

router = APIRouter(prefix="/warehouses", tags=["warehouses"])


@router.get("", response_model=list[WarehouseOut])
def list_warehouses(db: Session = Depends(get_db)):
    return db.scalars(select(Warehouse).order_by(Warehouse.id)).all()


@router.post("", response_model=WarehouseOut, status_code=201)
def create_warehouse(body: WarehouseIn, db: Session = Depends(get_db)):
    warehouse = Warehouse(name=body.name, city=body.city)
    db.add(warehouse)
    db.commit()
    db.refresh(warehouse)
    return warehouse
