from fastapi import FastAPI

app = FastAPI(title="OAuth demo")


demo_client = {
    "client_id": "abc-123",
    "redirect_uri": "http://localhost:8000/callback",
    "allowed_scopes": ["profile", "calendar.read"],
}


demo_user = {
    "user_id": "user-1",
    "username": "lalit",
}

in_memory_store = {}


@app.get("/health")
def get_health():
    return {"health": "ok"}