import jwt
import secrets
from datetime import datetime, timedelta, timezone

JWT_SECRET = secrets.token_hex(32)


def create_access_token(user_idn,user_role):
    payload = {
    "sub": user_idn,
    "role": user_role,
    "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
    }
    token = jwt.encode(
    payload,
    JWT_SECRET,
    algorithm="HS256",
    )
    return token
    