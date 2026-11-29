# TradingView → FiveSocket MT5 webhook

Turn a TradingView alert into a MetaTrader 5 market order through [FiveSocket](https://fivesocket.com)'s hosted REST API.

Works **without a Windows PC, VPS or open MT5 terminal**. FiveSocket runs the terminal; your alert hits n8n or a small Python relay, which calls `POST /v1/accounts/{accountId}/execution/orders`.

## What is in this repo

| Path | Purpose |
| --- | --- |
| [`n8n/tradingview-to-fivesocket.json`](n8n/tradingview-to-fivesocket.json) | Importable n8n workflow: Webhook → secret check → HTTP Request to FiveSocket |
| [`tradingview-alert.json`](tradingview-alert.json) | TradingView alert message template |
| [`python/relay.py`](python/relay.py) | FastAPI relay that does the same job without n8n |

## Before you start

1. Link an MT5 account in [FiveSocket](https://app.fivesocket.com) and copy its account ID.
2. Create an API key with the `trading:execute` scope.
3. Enable trading once with a symbol allowlist (`PUT /v1/accounts/{accountId}/execution`). See [TradingView alerts](https://docs.fivesocket.com/tradingview-alerts#policy).
4. Use a **demo** account for the first test. An order on a live account is a real trade.

## Option A: n8n

1. Import [`n8n/tradingview-to-fivesocket.json`](n8n/tradingview-to-fivesocket.json).
2. Create a **Header Auth** credential: Name `Authorization`, Value `Bearer mt5_live_...`. Select it on **Place Market Order**.
3. Open **Configure Alert Secret**: set `alertToken` to a long random string and `accountId` to your account ID.
4. Activate the workflow and copy the Webhook production URL.
5. In TradingView, create an alert with **Webhook URL** set to that URL and the message from [`tradingview-alert.json`](tradingview-alert.json) (replace the token and use your broker's exact symbol name).

Sticky notes on the canvas cover setup. Full node settings: [docs.fivesocket.com/n8n](https://docs.fivesocket.com/n8n).

## Option B: Python relay

```bash
pip install -r requirements.txt
export ALERT_TOKEN="a-long-random-string"
export FIVESOCKET_KEY="mt5_live_..."
export FIVESOCKET_ACCOUNT_ID="acc_..."
uvicorn python.relay:app --host 0.0.0.0 --port 8080
```

Point the TradingView webhook at `https://your-host/webhook` with the same JSON message. The relay checks the token, builds a 31-character `clientOrderId`, and posts the order with an `Idempotency-Key` so retries are safe.

## Alert message

```json
{
    "token": "a-long-random-string",
    "id": "{{timenow}}",
    "symbol": "EURUSD",
    "side": "{{strategy.order.action}}",
    "volume": "0.10"
}
```

Type the symbol yourself. A TradingView ticker is often not the name your MT5 broker uses.

## Order body FiveSocket expects

```json
{
    "clientOrderId": "tv-2026-11-29T12:00:00Z",
    "symbol": "EURUSD",
    "side": "buy",
    "type": "market",
    "volume": "0.10"
}
```

- `clientOrderId` is 1–31 characters: letters, digits, `.`, `_`, `:` and `-`.
- Volume and prices are decimal strings.
- A `202` with `outcome: "commit_unknown"` means poll `GET /v1/accounts/{accountId}/execution/commands/{commandId}` and do **not** send a new order.

## Links

- Overview: [fivesocket.com/n8n-to-mt5](https://fivesocket.com/n8n-to-mt5)
- Docs: [docs.fivesocket.com](https://docs.fivesocket.com) · [TradingView](https://docs.fivesocket.com/tradingview-alerts) · [n8n](https://docs.fivesocket.com/n8n) · [Python](https://docs.fivesocket.com/python)
- API reference: [docs.fivesocket.com](https://docs.fivesocket.com) (OpenAPI)

## Licence

MIT. See [LICENSE](LICENSE).
