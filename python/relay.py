import os
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

BASE = "https://api.fivesocket.com/v1"
ALERT_TOKEN = os.environ["ALERT_TOKEN"]
FIVESOCKET_KEY = os.environ["FIVESOCKET_KEY"]
ACCOUNT_ID = os.environ["FIVESOCKET_ACCOUNT_ID"]

app = FastAPI(title="TradingView to FiveSocket MT5 relay")


class Alert(BaseModel):
    token: str
    id: str = Field(min_length=1)
    symbol: str = Field(min_length=1, max_length=64)
    side: Literal["buy", "sell"]
    volume: str


@app.post("/webhook")
async def webhook(alert: Alert, request: Request):
    if alert.token != ALERT_TOKEN:
        raise HTTPException(status_code=403, detail="forbidden")

    client_order_id = f"tv-{alert.id}"[:31]
    body = {
        "clientOrderId": client_order_id,
        "symbol": alert.symbol,
        "side": alert.side,
        "type": "market",
        "volume": alert.volume,
    }
    headers = {
        "Authorization": f"Bearer {FIVESOCKET_KEY}",
        "Content-Type": "application/json",
        "Idempotency-Key": client_order_id,
    }
    async with httpx.AsyncClient(timeout=240.0) as client:
        response = await client.post(
            f"{BASE}/accounts/{ACCOUNT_ID}/execution/orders",
            headers=headers,
            json=body,
        )
    return Response(
        content=response.content,
        status_code=response.status_code,
        media_type=response.headers.get("content-type", "application/json"),
    )


@app.get("/health")
async def health():
    return JSONResponse({"ok": True})
