from fastapi import FastAPI, HTTPException, Header
import jwt
from security import JWT_SECRET, create_access_token, decode_access_token


app = FastAPI(title="JWT demonstration")

data = {
    1:
    {"user": "lalit",
    "password": "abc",
     "role": "customer" }
}

@app.post("/auth/login")
def login(user: str, password: str):
    for value in data.values():
        if value["user"] == user and value["password"] == password:
            token = create_access_token(user_id=user, user_role=value["role"])
            # print(jwt.decode(token, key=JWT_SECRET, algorithms=["HS256"]))
            return {
                "access_token": token,
                "token_type": "bearer"
            }
    raise HTTPException(
        status_code=401
    )


@app.get("/profile")
def get_profile(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )
    token = authorization.removeprefix("Bearer ")
    token = token.strip()
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )

    validated_claims = decode_access_token(token)
    if validated_claims is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
        )
    return validated_claims



