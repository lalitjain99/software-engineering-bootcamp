from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from security import create_access_token, decode_access_token


app = FastAPI(title="JWT demonstration")

data = {
    1:
    {"user": "lalit",
    "password": "abc",
     "role": "admin" }
}

bearer_scheme = HTTPBearer(auto_error=False)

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
def get_profile(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if not credentials or not credentials.scheme == "Bearer":
        raise HTTPException(
            status_code=401,
            detail="Missing Bearer token"
        )
    token = credentials.credentials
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

@app.get("/admin")
def get_role(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if not credentials or not credentials.scheme == "Bearer":
        raise HTTPException(
            status_code=401,
            detail="Missing Bearer token"
        )
    token = credentials.credentials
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

    if validated_claims["role"] != "admin":
        raise HTTPException(
            status_code= 403,
            detail="authentication succeeded, but permission is insufficient"
        )
    return {"valid user": "you have permission to access database"}



