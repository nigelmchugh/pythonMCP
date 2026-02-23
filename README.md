# Plaid Banking MCP Server

A Python [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server that integrates with Plaid's banking APIs to provide account and transaction data to AI assistants. Runs locally with Claude Desktop via stdio, or deployed as a serverless HTTP API on Vercel.

## Features

- **5 MCP Tools** — query accounts, balances, and transaction history
- **Dual runtime modes** — local stdio for Claude Desktop, HTTP for Vercel
- **Plaid sandbox** — start testing immediately without real credentials
- **Shared core** — same `PlaidClient` powers both deployment modes

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                     Claude Desktop                           │
│               (or any MCP-compatible client)                 │
└──────────────────────────┬───────────────────────────────────┘
                           │ MCP over stdio
                           ▼
              ┌────────────────────────┐
              │        main.py         │  ← local entry point
              │  (stdio transport)     │
              └────────────┬───────────┘
                           │
                           ▼
              ┌────────────────────────┐
              │    src/server.py       │  ← MCP tool definitions
              │   PlaidMCPServer       │     & request routing
              └────────────┬───────────┘
                           │
                    ┌──────┘
                    │  (shared)
                    ▼
        ┌─────────────────────────┐
        │   src/plaid_client.py   │  ← Plaid SDK wrapper
        │      PlaidClient        │
        └────────────┬────────────┘
                     │ HTTPS
                     ▼
        ┌─────────────────────────┐
        │        Plaid API        │
        │  sandbox / production   │
        └─────────────────────────┘


  Vercel deployment (HTTP path):
  ┌──────────────┐     POST /api/mcp     ┌───────────────────┐
  │  HTTP client │ ───────────────────► │  api/mcp.py        │
  └──────────────┘                       │  (handler class)   │
                                         └────────┬──────────┘
                                                  │
                                                  ▼
                                       src/plaid_client.py
                                                  │
                                                  ▼
                                            Plaid API
```

### Key Components

| File | Purpose |
|------|---------|
| `main.py` | Entry point for local/Claude Desktop mode — runs the MCP stdio server |
| `start_mcp.sh` | Shell wrapper that launches `main.py` using the virtualenv Python |
| `src/server.py` | `PlaidMCPServer` — registers the 5 MCP tools and routes `call_tool` requests |
| `src/plaid_client.py` | `PlaidClient` — wraps the Plaid Python SDK; shared by both runtime modes |
| `api/mcp.py` | Vercel serverless function — exposes the same tools over HTTP POST |
| `api/index.py` | Health-check endpoint (`GET /`) for Vercel deployments |
| `get_plaid_token.py` | One-time helper to generate a Plaid sandbox access token |
| `test_plaid.py` | Integration test against your configured Plaid credentials |

### Transport modes

**Stdio (local)** — `main.py` uses the `mcp` library's `stdio_server` transport. Claude Desktop spawns the process and communicates over stdin/stdout using the MCP JSON-RPC protocol.

**HTTP (Vercel)** — `api/mcp.py` uses Python's `BaseHTTPRequestHandler`. The MCP framing is simplified: callers send `{"tool": "<name>", "arguments": {...}}` as a plain JSON POST body and receive `{"result": ...}` back. There is no MCP session negotiation; the Plaid logic is called directly from the handler.

## Available Tools

| Tool | Description | Required arguments |
|------|-------------|-------------------|
| `get_accounts` | List all connected bank accounts | — |
| `get_account_details` | Full details for one account | `account_id` |
| `get_account_balance` | Current & available balance | `account_id` |
| `get_account_transactions` | Transaction history for one account | `account_id` (`days`, `limit` optional) |
| `get_all_transactions` | Transactions across all accounts | (`days`, `limit` optional) |

## Quick Start

### 1. Get Plaid credentials

1. Sign up at [dashboard.plaid.com/signup](https://dashboard.plaid.com/signup) (free)
2. Go to **Team Settings → Keys**
3. Copy your **Client ID** and **Sandbox secret**

### 2. Install dependencies

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
PLAID_CLIENT_ID=your_client_id_here
PLAID_SECRET=your_sandbox_secret_here
PLAID_ENV=sandbox
PLAID_ACCESS_TOKEN=             # filled in next step
```

### 4. Generate a sandbox access token

```bash
python get_plaid_token.py
```

Copy the printed token into `PLAID_ACCESS_TOKEN` in `.env`.

### 5. Verify the connection

```bash
python test_plaid.py
```

You should see account and transaction data from a simulated Chase sandbox account.

## Usage

### Claude Desktop (stdio)

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "plaid-banking": {
      "command": "/absolute/path/to/pythonMCP/start_mcp.sh",
      "env": {
        "PLAID_CLIENT_ID": "your_client_id",
        "PLAID_SECRET": "your_secret",
        "PLAID_ENV": "sandbox",
        "PLAID_ACCESS_TOKEN": "access-sandbox-..."
      }
    }
  }
}
```

Restart Claude Desktop. You can then ask things like:
- "What accounts do I have?"
- "Show me my transactions from the last 7 days"
- "What's the balance on account X?"

### Run the stdio server manually

```bash
python main.py
# or, using the venv wrapper:
./start_mcp.sh
```

### Deploy to Vercel

```bash
npm install -g vercel
vercel

# Set environment variables
vercel env add PLAID_CLIENT_ID
vercel env add PLAID_SECRET
vercel env add PLAID_ACCESS_TOKEN
vercel env add PLAID_ENV
```

### HTTP API (after Vercel deployment)

```bash
# Health check
curl https://your-deployment.vercel.app/api/index

# Call a tool
curl -X POST https://your-deployment.vercel.app/api/mcp \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_accounts", "arguments": {}}'

curl -X POST https://your-deployment.vercel.app/api/mcp \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_account_transactions", "arguments": {"account_id": "...", "days": 7}}'
```

## API Reference

### get_accounts

Returns all accounts linked to the access token.

```json
[
  {
    "account_id": "BxBXxLj1m4HMXBm9WZZmCWVbPjX16EHwv99vp",
    "name": "Plaid Checking",
    "official_name": "Plaid Gold Standard 0% Interest Checking",
    "type": "depository",
    "subtype": "checking",
    "mask": "0000",
    "balances": {
      "current": 100.00,
      "available": 100.00,
      "limit": null,
      "iso_currency_code": "USD"
    }
  }
]
```

### get_account_details

**Arguments:** `account_id` (string, required)

Returns the same shape as one element of `get_accounts`.

### get_account_balance

**Arguments:** `account_id` (string, required)

```json
{
  "current": 100.00,
  "available": 100.00,
  "limit": null,
  "iso_currency_code": "USD"
}
```

### get_account_transactions

**Arguments:**
- `account_id` (string, required)
- `days` (integer, optional, default `30`)
- `limit` (integer, optional, default `100`)

```json
[
  {
    "transaction_id": "lPNjeW1nR6CDn5okmGQ6hEpMo4lLNoSrzqDje",
    "account_id": "BxBXxLj1m4HMXBm9WZZmCWVbPjX16EHwv99vp",
    "amount": 12.74,
    "date": "2024-01-15",
    "name": "Starbucks",
    "merchant_name": "Starbucks",
    "category": ["Food and Drink", "Restaurants"],
    "pending": false,
    "iso_currency_code": "USD"
  }
]
```

### get_all_transactions

**Arguments:**
- `days` (integer, optional, default `30`)
- `limit` (integer, optional, default `100`)

Same shape as `get_account_transactions` but across all accounts.

## Project Structure

```
pythonMCP/
├── api/
│   ├── index.py           # Vercel health-check endpoint (GET /)
│   └── mcp.py             # Vercel serverless MCP endpoint (POST /api/mcp)
├── src/
│   ├── __init__.py
│   ├── plaid_client.py    # Plaid SDK wrapper (shared core)
│   └── server.py          # MCP server — tool definitions & routing
├── main.py                # Local stdio entry point
├── start_mcp.sh           # Venv-aware startup wrapper for Claude Desktop
├── get_plaid_token.py     # Generate a Plaid sandbox access token
├── test_plaid.py          # Integration tests
├── requirements.txt       # Python dependencies
├── vercel.json            # Vercel deployment config
└── .env.example           # Environment variable template
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `PLAID_CLIENT_ID` | Your Plaid Client ID (from the dashboard) |
| `PLAID_SECRET` | Plaid secret for the target environment |
| `PLAID_ENV` | `sandbox`, `development`, or `production` |
| `PLAID_ACCESS_TOKEN` | Access token for the linked bank item |

## Troubleshooting

**`UNAUTHORIZED`** — Check that `PLAID_CLIENT_ID` and `PLAID_SECRET` are correct and that you're using the secret for the right environment (sandbox vs production).

**`INVALID_ACCESS_TOKEN`** — Re-run `python get_plaid_token.py` and update `PLAID_ACCESS_TOKEN` in your `.env`.

**No transactions returned** — Sandbox accounts have limited test data. Try a wider `days` range, or check the item status in the Plaid dashboard.

**Claude Desktop doesn't see the server** — Ensure the path in `claude_desktop_config.json` is absolute and that `start_mcp.sh` is executable (`chmod +x start_mcp.sh`).

## Going to Production

1. Apply for Production access in the Plaid dashboard
2. Implement [Plaid Link](https://plaid.com/docs/link/) so users can connect their real bank accounts
3. Exchange the Link token for a permanent access token
4. Set `PLAID_ENV=production` and use your production secret
5. Store access tokens securely (database, secrets manager)
6. Handle [Plaid webhooks](https://plaid.com/docs/api/webhooks/) for real-time transaction updates

## Dependencies

- [mcp](https://pypi.org/project/mcp/) >= 1.0.0 — Model Context Protocol SDK
- [plaid-python](https://pypi.org/project/plaid-python/) >= 20.0.0 — Official Plaid Python client
- [pydantic](https://pypi.org/project/pydantic/) >= 2.0.0
- [python-dotenv](https://pypi.org/project/python-dotenv/) >= 1.0.0

## Resources

- [Plaid Documentation](https://plaid.com/docs/)
- [Plaid API Reference](https://plaid.com/docs/api/)
- [MCP Specification](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

## License

MIT
