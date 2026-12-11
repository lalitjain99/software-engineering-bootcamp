from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from pathlib import Path
import os
import secrets
from datetime import datetime, timedelta, timezone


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

authorization_codes = {}


@app.get("/health")
def get_health():
    return {"health": "ok"}


@app.get("/oauth/authorize")
def authorize_client(client_id: str, 
                     redirect_uri: str,
                     scope: str,
                     user_id: str,
                     consent: bool):
    if client_id == demo_client["client_id"] and \
    redirect_uri == demo_client["redirect_uri"] and \
    scope in demo_client["allowed_scopes"] and \
    user_id == demo_user["user_id"] and \
    consent:
        code = secrets.token_urlsafe(32)
        authorization_codes[code] = {
            "client_id": client_id,
            "user_id": user_id,
            "redirect_uri": redirect_uri,
            "scope": scope,
            "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5),
            "used": False,
        }
        return {"code": code}
    raise HTTPException(
        status_code=404,
        detail="Bad Request"
    )