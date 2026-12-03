from fastapi import FastAPI


app = FastAPI(title="JWT demonstration")

data = {
    1:
    {"user": "lalit",
    "password": "abc" }
}

app.post("/auth/login")
def login(user: str,password: any):
    for value in data.values():
        if value["user"] == user and value["password"] == password:
            
