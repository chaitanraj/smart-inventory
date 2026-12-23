import logging
from datetime import timedelta

import pandas as pd
from cmdstanpy.utils import get_logger
from prophet import Prophet
from sqlalchemy import func, select

from shared.models import StockLevel, StockMovement

get_logger().setLevel(logging.WARNING)

latest = {}


def refresh(db):
    latest.clear()
    today = db.scalar(select(func.current_date()))
    start = today - timedelta(days=60)
    day = func.date(StockMovement.created_at)
    rows = db.scalars(select(StockLevel).order_by(StockLevel.id)).all()
    for row in rows:
        totals = {
            date: total
            for date, total in db.execute(
                select(day, func.sum(StockMovement.quantity))
                .where(
                    StockMovement.product_id == row.product_id,
                    StockMovement.warehouse_id == row.warehouse_id,
                    StockMovement.movement_type == "OUT",
                    day >= start,
                    day < today,
                )
                .group_by(day)
            )
        }
        if len(totals) < 14:
            continue
        dates = pd.date_range(start, periods=60)
        history = pd.DataFrame({"ds": dates, "y": [totals.get(d.date(), 0) for d in dates]})
        try:
            model = Prophet(
                weekly_seasonality=True, yearly_seasonality=False, daily_seasonality=False
            )
            model.fit(history)
            future = model.make_future_dataframe(periods=3, include_history=False)
            latest[row.id] = float(model.predict(future)["yhat"].clip(lower=0).sum())
        except Exception:
            continue
    print(f"Forecast ready for {len(latest)} of {len(rows)} items")
