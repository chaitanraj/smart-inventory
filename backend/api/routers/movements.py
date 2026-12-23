from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from api.deps import get_db
from api.schemas import DailyTotal, MovementCreated, MovementIn, MovementOut
from shared.models import Product, StockLevel, StockMovement, Warehouse

router = APIRouter(prefix="/movements", tags=["movements"])


@router.get("", response_model=list[MovementOut])
def list_movements(
    product_id: int | None = None,
    warehouse_id: int | None = None,
    limit: int = Query(50, ge=1),
    db: Session = Depends(get_db),
):
    query = (
        select(
            StockMovement.id,
            StockMovement.product_id,
            Product.sku,
            Product.name.label("product_name"),
            StockMovement.warehouse_id,
            Warehouse.name.label("warehouse_name"),
            StockMovement.movement_type,
            StockMovement.quantity,
            StockMovement.created_at,
        )
        .join(Product, Product.id == StockMovement.product_id)
        .join(Warehouse, Warehouse.id == StockMovement.warehouse_id)
        .order_by(StockMovement.created_at.desc(), StockMovement.id.desc())
        .limit(limit)
    )
    if product_id is not None:
        query = query.where(StockMovement.product_id == product_id)
    if warehouse_id is not None:
        query = query.where(StockMovement.warehouse_id == warehouse_id)
    return db.execute(query).all()


@router.post("", response_model=MovementCreated, status_code=201)
def create_movement(body: MovementIn, db: Session = Depends(get_db)):
    with db.begin():
        stock = db.scalar(
            select(StockLevel)
            .where(
                StockLevel.product_id == body.product_id,
                StockLevel.warehouse_id == body.warehouse_id,
            )
            .with_for_update()
        )
        if stock is None:
            raise HTTPException(404, "Stock row not found")
        if body.movement_type == "OUT" and body.quantity > stock.quantity:
            raise HTTPException(409, "Insufficient stock")

        stock.quantity += body.quantity if body.movement_type == "IN" else -body.quantity
        stock.updated_at = func.now()

        movement = StockMovement(**body.model_dump())
        db.add(movement)
        db.flush()
        db.execute(text("SELECT pg_notify('stock_changed', :id)"), {"id": str(stock.id)})

        return MovementCreated(
            **body.model_dump(),
            id=movement.id,
            created_at=movement.created_at,
            new_quantity=stock.quantity,
        )


@router.get("/daily", response_model=list[DailyTotal])
def daily_movements(days: int = Query(30, ge=1), db: Session = Depends(get_db)):
    day = func.date(StockMovement.created_at)
    total_in = func.sum(StockMovement.quantity).filter(StockMovement.movement_type == "IN")
    total_out = func.sum(StockMovement.quantity).filter(StockMovement.movement_type == "OUT")
    query = (
        select(
            day.label("date"),
            func.coalesce(total_in, 0).label("total_in"),
            func.coalesce(total_out, 0).label("total_out"),
        )
        .where(day > func.current_date() - days)
        .group_by(day)
        .order_by(day)
    )
    return db.execute(query).all()
