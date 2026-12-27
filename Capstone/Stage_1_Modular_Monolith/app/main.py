from fastapi import FastAPI

from app.routers import products

app = FastAPI(title="Stage 1 Application Development")

app.include_router(products.router, prefix="/api/v1")


@app.get("/health")
def get_health():
    return {"status": "ok"}
