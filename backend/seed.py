import argparse
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select, text

from shared.db import SessionLocal
from shared.models import Alert, Product, StockLevel, StockMovement, Warehouse

DAYS = 90
TAIL_DAYS = 14
SPIKE_DAYS = 7

LOW_ROWS = {0, 10}
FAST_ROWS = {5, 19}

WAREHOUSES = [
    ("Noida Central Warehouse", "Noida"),
    ("Mumbai Port Warehouse", "Mumbai"),
    ("Bengaluru Tech Park Warehouse", "Bengaluru"),
]

PRODUCTS = [
    ("ELC-MOU-001", "Wireless Mouse"),
    ("ELC-KEY-002", "Mechanical Keyboard"),
    ("ELC-CHG-003", "65W USB-C Charger"),
    ("ELC-EAR-004", "Bluetooth Earbuds"),
    ("HOM-BTL-005", "Steel Water Bottle 1L"),
    ("HOM-LMP-006", "LED Desk Lamp"),
    ("OFF-NBK-007", "A5 Ruled Notebook"),
    ("OFF-PEN-008", "Gel Pen Pack of 10"),
]


def simulate(row, now):
    base = random.randint(5, 15)
    reorder_level = base * 5
    stock = base * 12
    dates = [now - timedelta(days=DAYS - 1 - d) for d in range(DAYS)]

    outs = []
    for d, date in enumerate(dates):
        qty = base * random.uniform(0.8, 1.2)
        if date.weekday() >= 5:
            qty *= 1.5
        if row in FAST_ROWS and d >= DAYS - SPIKE_DAYS:
            qty *= 5
        outs.append(round(qty))

    target = None
    if row in LOW_ROWS:
        target = reorder_level - 2
    if row in FAST_ROWS:
        target = reorder_level + base

    movements = []
    for d, date in enumerate(dates):
        restock = 0
        if target is not None and d >= DAYS - TAIL_DAYS:
            if d == DAYS - TAIL_DAYS:
                restock = sum(outs[d:]) + target - stock
        elif stock - outs[d] <= reorder_level:
            restock = base * 7

        if restock:
            movements.append(("IN", restock, date - timedelta(hours=1)))
        movements.append(("OUT", outs[d], date))
        stock += restock - outs[d]

    return stock, reorder_level, movements


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--if-empty", action="store_true")
    args = parser.parse_args()

    random.seed(42)
    now = datetime.now(timezone.utc)

    with SessionLocal() as session:
        if args.if_empty and session.scalar(select(Product.id).limit(1)) is not None:
            print("Data exists, skipping seed")
            return

        session.execute(text(
            "TRUNCATE products, warehouses, stock_levels, stock_movements, alerts "
            "RESTART IDENTITY CASCADE"
        ))

        products = [Product(sku=sku, name=name) for sku, name in PRODUCTS]
        warehouses = [Warehouse(name=name, city=city) for name, city in WAREHOUSES]
        session.add_all(products + warehouses)
        session.flush()

        pairs = [(p, w) for p in products for w in warehouses]
        for row, (p, w) in enumerate(pairs):
            quantity, reorder_level, movements = simulate(row, now)
            session.add(StockLevel(
                product_id=p.id, warehouse_id=w.id,
                quantity=quantity, reorder_level=reorder_level,
            ))
            session.add_all([
                StockMovement(
                    product_id=p.id, warehouse_id=w.id,
                    movement_type=kind, quantity=qty, created_at=created_at,
                )
                for kind, qty, created_at in movements
            ])
        session.commit()

        for model in (Product, Warehouse, StockLevel, StockMovement, Alert):
            count = session.scalar(select(func.count()).select_from(model))
            print(f"{model.__tablename__}: {count}")


if __name__ == "__main__":
    main()
