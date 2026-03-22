from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Annotated
from datetime import datetime
import re

app = FastAPI(title="Задание 5.5 — CommonHeaders (DRY)")


class CommonHeaders(BaseModel):
    user_agent: str
    accept_language: str


def get_common_headers(
    user_agent: Annotated[str | None, Header()] = None,
    accept_language: Annotated[str | None, Header()] = None,
) -> CommonHeaders:
    if not user_agent or not accept_language:
        raise HTTPException(
            status_code=400,
            detail="Missing required headers: User-Agent, Accept-Language",
        )

    # Опциональная валидация формата Accept-Language
    pattern = r"^[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*(,\s*[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*(;\s*q\s*=\s*(0(\.\d{0,3})?|1(\.0{0,3})?))?)*$"
    if not re.match(pattern, accept_language):
        raise HTTPException(
            status_code=400,
            detail="Invalid Accept-Language header format",
        )

    return CommonHeaders(
        user_agent=user_agent,
        accept_language=accept_language,
    )


@app.get("/headers")
def headers_route(
    user_agent: Annotated[str | None, Header()] = None,
    accept_language: Annotated[str | None, Header()] = None,
):
    common = get_common_headers(user_agent, accept_language)
    return {
        "User-Agent": common.user_agent,
        "Accept-Language": common.accept_language,
    }


@app.get("/info")
def info_route(
    user_agent: Annotated[str | None, Header()] = None,
    accept_language: Annotated[str | None, Header()] = None,
):
    common = get_common_headers(user_agent, accept_language)

    content = {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": common.user_agent,
            "Accept-Language": common.accept_language,
        },
    }

    server_time = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    return JSONResponse(
        content=content,
        headers={"X-Server-Time": server_time},
    )
