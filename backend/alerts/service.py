from datetime import timedelta

from sqlalchemy import func, select

from alerts.rules import is_fast_depleting, is_low_stock
from shared.models import Alert, Product, StockLevel, StockMovement, Warehouse


def check_stock(db, stock_level_id):
    row = db.execute(
        select(StockLevel, Product.name, Warehouse.city)
        .join(Product, Product.id == StockLevel.product_id)
        .join(Warehouse, Warehouse.id == StockLevel.warehouse_id)
        .where(StockLevel.id == stock_level_id)
    ).first()
    if row is None:
        return False
    stock, product, warehouse = row

    total_out = db.scalar(
        select(func.coalesce(func.sum(StockMovement.quantity), 0)).where(
            StockMovement.product_id == stock.product_id,
            StockMovement.warehouse_id == stock.warehouse_id,
            StockMovement.movement_type == "OUT",
            StockMovement.created_at >= func.now() - timedelta(days=7),
        )
    )
    avg_daily_out = total_out / 7

    low = is_low_stock(stock.quantity, stock.reorder_level)
    low_message = (
        f"{product} at {warehouse} is low: "
        f"{stock.quantity} left, reorder level {stock.reorder_level}"
    )

    fast = is_fast_depleting(stock.quantity, avg_daily_out)
    days = round(stock.quantity / avg_daily_out) if fast else 0
    if days < 1:
        left = "less than 1 day"
    elif days == 1:
        left = "about 1 day"
    else:
        left = f"about {days} days"
    fast_message = f"{product} at {warehouse} may run out in {left}"

    changed = False
    for alert_type, active, message in (
        ("LOW_STOCK", low, low_message),
        ("FAST_DEPLETING", fast, fast_message),
    ):
        alert = db.scalar(
            select(Alert)
            .where(
                Alert.product_id == stock.product_id,
                Alert.warehouse_id == stock.warehouse_id,
                Alert.alert_type == alert_type,
                Alert.status == "OPEN",
            )
            .limit(1)
        )
        if active and alert is None:
            db.add(
                Alert(
                    product_id=stock.product_id,
                    warehouse_id=stock.warehouse_id,
                    alert_type=alert_type,
                    status="OPEN",
                    message=message,
                )
            )
            print(f"Created {alert_type}: {message}")
            changed = True
        elif not active and alert is not None:
            alert.status = "RESOLVED"
            alert.resolved_at = func.now()
            print(f"Resolved {alert_type}: {product} at {warehouse}")
            changed = True
    return changed


def check_all(db):
    changed = False
    for stock_level_id in db.scalars(select(StockLevel.id).order_by(StockLevel.id)).all():
        if check_stock(db, stock_level_id):
            changed = True
    return changed
