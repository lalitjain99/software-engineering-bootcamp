from fastapi import FastAPI, HTTPException
from security import create_access_token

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
            token = create_access_token(user_idn=user,user_role=value["role"])
            return token
        raise HTTPException(
            status_code=401
        )


