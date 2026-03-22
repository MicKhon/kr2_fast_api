from fastapi import FastAPI, Response, Cookie, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid
from itsdangerous import URLSafeSerializer, BadSignature

app = FastAPI(title="Задание 5.2 — Cookie с подписью (itsdangerous)")

SECRET_KEY = "super-secret-key-for-signing"
serializer = URLSafeSerializer(SECRET_KEY)

# Простая «база» пользователей
fake_users_db = {
    "user123": {
        "username": "user123",
        "password": "password123",
        "name": "Алексей",
        "email": "alex@example.com",
    }
}

# Хранилище: user_id (UUID) -> username
user_id_map: dict[str, str] = {}


class LoginData(BaseModel):
    username: str
    password: str


@app.post("/login")
def login(data: LoginData, response: Response):
    user = fake_users_db.get(data.username)
    if not user or user["password"] != data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id = str(uuid.uuid4())
    user_id_map[user_id] = data.username

    # itsdangerous формирует строку вида <payload>.<signature>
    token = serializer.dumps(user_id)

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=3600,
    )
    return {"message": "Logged in successfully"}


@app.get("/profile")
def profile(session_token: Optional[str] = Cookie(default=None)):
    if session_token is None:
        raise HTTPException(
            status_code=401, detail={"message": "Unauthorized"}
        )

    try:
        user_id = serializer.loads(session_token)
    except BadSignature:
        raise HTTPException(
            status_code=401, detail={"message": "Unauthorized"}
        )

    username = user_id_map.get(user_id)
    if username is None:
        raise HTTPException(
            status_code=401, detail={"message": "Unauthorized"}
        )

    user = fake_users_db[username]
    return {
        "user_id": user_id,
        "username": user["username"],
        "name": user["name"],
        "email": user["email"],
    }
