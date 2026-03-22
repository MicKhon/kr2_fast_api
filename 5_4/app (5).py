from fastapi import FastAPI, Request, HTTPException

app = FastAPI(title="Задание 5.4 — Заголовки запроса")


@app.get("/headers")
def get_headers(request: Request):
    user_agent = request.headers.get("user-agent")
    accept_language = request.headers.get("accept-language")

    if not user_agent or not accept_language:
        raise HTTPException(
            status_code=400,
            detail="Missing required headers: User-Agent, Accept-Language",
        )

    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language,
    }
