import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field


class ProductIn(BaseModel):
    sku: str
    name: str


class ProductOut(BaseModel):
    id: int
    sku: str
    name: str


class WarehouseIn(BaseModel):
    name: str
    city: str


class WarehouseOut(BaseModel):
    id: int
    name: str
    city: str


class StockOut(BaseModel):
    id: int
    product_id: int
    sku: str
    product_name: str
    warehouse_id: int
    warehouse_name: str
    quantity: int
    reorder_level: int
    updated_at: dt.datetime


class MovementIn(BaseModel):
    product_id: int
    warehouse_id: int
    movement_type: Literal["IN", "OUT"]
    quantity: int = Field(gt=0)


class MovementCreated(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    movement_type: str
    quantity: int
    created_at: dt.datetime
    new_quantity: int


class MovementOut(BaseModel):
    id: int
    product_id: int
    sku: str
    product_name: str
    warehouse_id: int
    warehouse_name: str
    movement_type: str
    quantity: int
    created_at: dt.datetime


class DailyTotal(BaseModel):
    date: dt.date
    total_in: int
    total_out: int


class AlertOut(BaseModel):
    id: int
    product_id: int
    sku: str
    product_name: str
    warehouse_id: int
    warehouse_name: str
    alert_type: str
    status: str
    message: str
    created_at: dt.datetime
    resolved_at: dt.datetime | None
