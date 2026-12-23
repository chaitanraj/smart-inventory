from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.deps import get_db
from api.schemas import ProductIn, ProductOut
from shared.models import Product, StockLevel, Warehouse

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductOut])
def list_products(db: Session = Depends(get_db)):
    return db.scalars(select(Product).order_by(Product.id)).all()


@router.post("", response_model=ProductOut, status_code=201)
def create_product(body: ProductIn, db: Session = Depends(get_db)):
    product = Product(sku=body.sku, name=body.name)
    db.add(product)
    try:
        db.flush()
        db.add_all([
            StockLevel(product_id=product.id, warehouse_id=warehouse_id, quantity=0, reorder_level=10)
            for warehouse_id in db.scalars(select(Warehouse.id))
        ])
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "SKU already exists")
    db.refresh(product)
    return product
