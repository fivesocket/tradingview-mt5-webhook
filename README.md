# TradingView to MT5 webhook relay

Send a TradingView alert straight to a MetaTrader 5 market order over the [FiveSocket MetaTrader 5 REST API](https://fivesocket.com/mt5-rest-api). Full step-by-step setup: [TradingView & n8n to MT5 guide](https://fivesocket.com/n8n-to-mt5).

You do not need a Windows PC, a forex VPS, or an open MT5 terminal. FiveSocket runs the terminal on our side. Your TradingView alert hits either the included n8n workflow or the small Python FastAPI relay, and that relay calls `POST /v1/accounts/{accountId}/execution/orders`.

## What is in this repo

| Path | Purpose |
| --- | --- |
| [`n8n/tradingview-to-fivesocket.json`](n8n/tradingview-to-fivesocket.json) | Importable n8n workflow that receives the webhook, checks the shared secret, and sends the order to FiveSocket |
| [`tradingview-alert.json`](tradingview-alert.json) | TradingView alert message template |
| [`python/relay.py`](python/relay.py) | Small FastAPI relay that does the same job without n8n |

## Before you start

1. Link an MT5 account at [app.fivesocket.com](https://app.fivesocket.com) and copy its account ID. Eligible workspaces can use one linked account free for 7 days or 100 calls, whichever comes first. No card is required. Paid plans charge upfront.
2. Create an API key with the `trading:execute` scope.
3. Enable trading once on that account with a symbol allowlist and max volume caps (`PUT /v1/accounts/{accountId}/execution`). See [TradingView alerts](https://docs.fivesocket.com/tradingview-alerts#policy).
4. Test on a demo account first. Any order sent to a live account executes a real trade.

## Option A: n8n

1. Import [`n8n/tradingview-to-fivesocket.json`](n8n/tradingview-to-fivesocket.json) into n8n.
2. Add a Header Auth credential with name `Authorization` and value `Bearer mt5_live_...`, then attach it to the Place Market Order node.
3. Open the Configure Alert Secret node and set `alertToken` to a long random string and `accountId` to your FiveSocket account ID.
4. Activate the workflow and copy its production Webhook URL.
5. In TradingView, create an alert pointing at that URL and paste the JSON from [`tradingview-alert.json`](tradingview-alert.json), replacing the token and symbol with your broker's exact symbol name.

Canvas notes cover every node field. Full settings live at [docs.fivesocket.com/n8n](https://docs.fivesocket.com/n8n).

## Option B: Python relay

```bash
pip install -r requirements.txt
export ALERT_TOKEN="a-long-random-string"
export FIVESOCKET_KEY="mt5_live_..."
export FIVESOCKET_ACCOUNT_ID="acc_..."
uvicorn python.relay:app --host 0.0.0.0 --port 8080
```

Point your TradingView alert webhook at `https://your-host/webhook` with the same JSON body. The relay checks the shared token, builds a 31-character `clientOrderId`, and sends an `Idempotency-Key` header so duplicate webhook deliveries do not open duplicate trades.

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

Type your broker's exact symbol name into the alert. TradingView tickers often omit suffixes like `.raw` or `m` that MT5 brokers require.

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

- `clientOrderId` must be 1 to 31 characters using letters, digits, `.`, `_`, `:`, or `-`.
- Pass `volume` and prices as decimal strings so floating-point rounding never changes lot size.
- If FiveSocket returns HTTP 202 with `outcome: "commit_unknown"`, poll `GET /v1/accounts/{accountId}/execution/commands/{commandId}` until the broker confirms the final state. Do not fire a second order.
- If your account has an FTMO, FundedNext, or The5ers prop-firm program configured in FiveSocket, orders that would breach daily loss or max drawdown rules are refused before reaching the broker.

## Related repos and links

- Python client (Mac and Linux, no dependencies): [fivesocket/fivesocket-python](https://github.com/fivesocket/fivesocket-python)
- Hosted MT5 MCP server (Claude, ChatGPT, Cursor): [fivesocket/mt5-mcp-server](https://github.com/fivesocket/mt5-mcp-server)
- Free prop drawdown, lot size, and VPS calculators: [fivesocket.com/tools](https://fivesocket.com/tools)
- Guide: [fivesocket.com/n8n-to-mt5](https://fivesocket.com/n8n-to-mt5)
- Docs and OpenAPI reference: [docs.fivesocket.com](https://docs.fivesocket.com)

## License

MIT. See [LICENSE](LICENSE).
