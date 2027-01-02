from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.exceptions.products import ProductNotFoundError
from app.routers import products

app = FastAPI(title="Stage 1 Application Development")

app.include_router(products.router, prefix="/api/v1")


@app.exception_handler(ProductNotFoundError)
async def product_not_found_handler(request: Request, exc: ProductNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


@app.get("/health")
def get_health():
    return {"status": "ok"}
