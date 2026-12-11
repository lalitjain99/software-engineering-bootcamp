import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET is missing. Set it in the OAuth/.env file or environment."
    )

def create_oidc_id_token(user_id: str, 
                      user_name: str,
                      client_id: str,
                      ):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "username": user_name,
        "iss": "http://localhost:8000",
        "aud": client_id,
        "iat": now,
        "exp": now + timedelta(minutes=5)
    }
    return jwt.encode(
        payload,
        JWT_SECRET,
        algorithm="HS256"
    )

