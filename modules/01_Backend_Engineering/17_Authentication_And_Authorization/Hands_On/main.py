from fastapi import FastAPI, HTTPException, Header, Depends
from security import create_access_token, decode_access_token
from utils import get_current_claims


app = FastAPI(title="JWT demonstration")

data = {
    1:
    {"user": "lalit",
    "password": "abc",
     "role": "admin" },
    2:
    {"user": "Sheffy",
    "password": "abcd",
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
def get_profile(claims = Depends(get_current_claims)):
    
    if claims is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
        )
    return claims

@app.get("/admin")
def get_admin_profile(claims = Depends(get_current_claims)):
    if claims.get("role") != "admin":
        raise HTTPException(
            status_code= 403,
            detail="authentication succeeded, but permission is insufficient"
        )
    return {"user": "you are a admin user"}



