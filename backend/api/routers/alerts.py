from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.deps import get_db
from api.schemas import AlertOut
from shared.models import Alert, Product, Warehouse

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertOut])
def list_alerts(
    status: Literal["OPEN", "RESOLVED"] | None = None,
    db: Session = Depends(get_db),
):
    query = (
        select(
            Alert.id,
            Alert.product_id,
            Product.sku,
            Product.name.label("product_name"),
            Alert.warehouse_id,
            Warehouse.name.label("warehouse_name"),
            Alert.alert_type,
            Alert.status,
            Alert.message,
            Alert.created_at,
            Alert.resolved_at,
        )
        .join(Product, Product.id == Alert.product_id)
        .join(Warehouse, Warehouse.id == Alert.warehouse_id)
        .order_by(Alert.created_at.desc(), Alert.id.desc())
    )
    if status is not None:
        query = query.where(Alert.status == status)
    return db.execute(query).all()
