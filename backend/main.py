"""Приём заявок с лендинга и отправка уведомления в Telegram."""

import html
import logging
import os
import time
from collections import defaultdict

import httpx
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

# не больше 5 заявок с одного IP за 10 минут
RATE_LIMIT = 5
RATE_WINDOW = 600

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("leads")

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

_hits: dict[str, list[float]] = defaultdict(list)


class Lead(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=5, max_length=30)
    child_age: str = Field(default="", max_length=50)
    message: str = Field(default="", max_length=1000)
    website: str = Field(default="", max_length=200)  # honeypot


def _rate_limited(ip: str) -> bool:
    now = time.time()
    _hits[ip] = [t for t in _hits[ip] if now - t < RATE_WINDOW]
    if len(_hits[ip]) >= RATE_LIMIT:
        return True
    _hits[ip].append(now)
    return False


@app.post("/api/lead")
async def create_lead(lead: Lead, request: Request):
    if lead.website:
        # бот заполнил скрытое поле — молча делаем вид, что всё хорошо
        return {"ok": True}

    ip = request.headers.get("x-forwarded-for", request.client.host).split(",")[0].strip()
    if _rate_limited(ip):
        raise HTTPException(status_code=429, detail="Слишком много заявок, попробуйте позже")

    text = (
        "🔔 <b>Новая заявка с сайта</b>\n\n"
        f"👤 Имя: {html.escape(lead.name)}\n"
        f"📞 Телефон: {html.escape(lead.phone)}\n"
        f"🧒 Возраст ребёнка: {html.escape(lead.child_age) or '—'}\n"
        f"💬 Комментарий: {html.escape(lead.message) or '—'}"
    )

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"},
        )

    if resp.status_code != 200:
        log.error("Telegram error %s: %s", resp.status_code, resp.text)
        raise HTTPException(status_code=502, detail="Не удалось отправить заявку")

    log.info("Lead sent: %s / %s", lead.name, lead.phone)
    return {"ok": True}


@app.get("/api/health")
async def health():
    return {"ok": True}
