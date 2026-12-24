from fastapi import FastAPI

app = FastAPI(title="Stage 1 Application Development")


@app.get("/health")
def get_health():
    return {"status": "ok"}
