from fastapi import FastAPI, Response, Cookie, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid
import time
import hmac
import hashlib

app = FastAPI(title="Задание 5.3 — Динамическое время жизни сессии")

SECRET_KEY = "super-secret-key-for-signing"

SESSION_TIMEOUT = 300      # 5 минут
REFRESH_THRESHOLD = 180    # 3 минуты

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


def create_signature(user_id: str, timestamp: str) -> str:
    """Создаёт HMAC-подпись для user_id и timestamp."""
    message = f"{user_id}.{timestamp}"
    return hmac.new(
        SECRET_KEY.encode(), message.encode(), hashlib.sha256
    ).hexdigest()


def build_token(user_id: str, timestamp: int) -> str:
    """Формирует cookie-значение: <user_id>.<timestamp>.<signature>"""
    ts_str = str(timestamp)
    signature = create_signature(user_id, ts_str)
    return f"{user_id}.{ts_str}.{signature}"


def verify_token(token: str) -> tuple[str, int]:
    """
    Проверяет и разбирает токен.
    Возвращает (user_id, timestamp) или бросает HTTPException.
    """
    parts = token.split(".")
    # UUID4 содержит дефисы, поэтому после split по точке будет
    # ровно 3 части: uuid (с дефисами внутри), timestamp, signature
    if len(parts) != 3:
        raise HTTPException(
            status_code=401, detail={"message": "Invalid session"}
        )

    user_id, ts_str, provided_signature = parts

    # Проверяем подпись
    expected_signature = create_signature(user_id, ts_str)
    if not hmac.compare_digest(provided_signature, expected_signature):
        raise HTTPException(
            status_code=401, detail={"message": "Invalid session"}
        )

    try:
        timestamp = int(ts_str)
    except ValueError:
        raise HTTPException(
            status_code=401, detail={"message": "Invalid session"}
        )

    return user_id, timestamp


@app.post("/login")
def login(data: LoginData, response: Response):
    user = fake_users_db.get(data.username)
    if not user or user["password"] != data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id = str(uuid.uuid4())
    user_id_map[user_id] = data.username

    now = int(time.time())
    token = build_token(user_id, now)

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=False,
        max_age=SESSION_TIMEOUT,
    )
    return {"message": "Logged in successfully"}


@app.get("/profile")
def profile(
    response: Response,
    session_token: Optional[str] = Cookie(default=None),
):
    if session_token is None:
        raise HTTPException(
            status_code=401, detail={"message": "Invalid session"}
        )

    user_id, last_activity = verify_token(session_token)

    now = int(time.time())
    elapsed = now - last_activity

    # Сессия истекла (>= 5 минут с последней активности)
    if elapsed >= SESSION_TIMEOUT:
        raise HTTPException(
            status_code=401, detail={"message": "Session expired"}
        )

    # Проверяем, что пользователь существует
    username = user_id_map.get(user_id)
    if username is None:
        raise HTTPException(
            status_code=401, detail={"message": "Invalid session"}
        )

    # Обновление куки: если прошло >= 3 минут и < 5 минут — обновляем
    if REFRESH_THRESHOLD <= elapsed < SESSION_TIMEOUT:
        new_token = build_token(user_id, now)
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            secure=False,
            max_age=SESSION_TIMEOUT,
        )

    user = fake_users_db[username]
    return {
        "user_id": user_id,
        "username": user["username"],
        "name": user["name"],
        "email": user["email"],
    }
