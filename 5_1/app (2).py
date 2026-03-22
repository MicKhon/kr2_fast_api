from fastapi import FastAPI, Response, Cookie, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid

app = FastAPI(title="Задание 5.1 — Cookie-аутентификация")

# Простая «база» пользователей
fake_users_db = {
    "user123": {
        "username": "user123",
        "password": "password123",
        "name": "Алексей",
        "email": "alex@example.com",
    }
}

# Хранилище активных сессий: session_token -> username
sessions: dict[str, str] = {}


class LoginData(BaseModel):
    username: str
    password: str


@app.post("/login")
def login(data: LoginData, response: Response):
    user = fake_users_db.get(data.username)
    if not user or user["password"] != data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    session_token = str(uuid.uuid4())
    sessions[session_token] = data.username

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
    )
    return {"message": "Logged in successfully"}


@app.get("/user")
def get_user(session_token: Optional[str] = Cookie(default=None)):
    if session_token is None or session_token not in sessions:
        raise HTTPException(
            status_code=401, detail={"message": "Unauthorized"}
        )

    username = sessions[session_token]
    user = fake_users_db[username]
    return {
        "username": user["username"],
        "name": user["name"],
        "email": user["email"],
    }
