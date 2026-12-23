import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.realtime import listen_to_db
from api.routers import alerts, movements, products, stock, warehouses, ws


@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(listen_to_db())
    yield
    task.cancel()


app = FastAPI(title="Smart Inventory API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(warehouses.router)
app.include_router(stock.router)
app.include_router(movements.router)
app.include_router(alerts.router)
app.include_router(ws.router)


@app.get("/health")
def health():
    return {"status": "ok"}
