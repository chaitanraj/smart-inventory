from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers import alerts, movements, products, stock, warehouses

app = FastAPI(title="Smart Inventory API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(warehouses.router)
app.include_router(stock.router)
app.include_router(movements.router)
app.include_router(alerts.router)


@app.get("/health")
def health():
    return {"status": "ok"}
