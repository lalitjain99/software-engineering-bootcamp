import jwt
import os
from pathlib import Path
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET is missing. Set it in the Hands_On/.env file or environment.")


def create_access_token(user_id: str, user_role: str):
    payload = {
        "sub": user_id,
        "role": user_role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
    }
    token = jwt.encode(
        payload,
        JWT_SECRET,
        algorithm="HS256",
    )
    return token
    