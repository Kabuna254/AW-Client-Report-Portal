# AW Client Report Portal

Portal for entering client financial data and generating **SACS** (cashflow) and **TCC** (net worth) PDF reports.

A **sample client** (James & Sarah Anderson) is pre-loaded on startup for demo purposes.

## Run locally

**Important:** run the server from the `backend` folder (not `frontend`).

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

Or double-click `start.bat` (Windows) / run `./start.sh` from the project root.

Open **http://127.0.0.1:8000** in your browser.

## Deploy to Railway

### Option A — Railway CLI (fastest)

1. Install the CLI: https://docs.railway.com/develop/cli
2. Log in and deploy from the project root:

```bash
cd AW-Client-Report-Portal
railway login
railway init
railway up
```

3. Generate a public URL:

```bash
railway domain
```

### Option B — Railway dashboard

1. Push this repo to GitHub.
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**.
3. Select the repo and set **Root Directory** to `AW-Client-Report-Portal` (if the repo root is `SAGAN`, use that subfolder).
4. Railway detects the `Dockerfile` automatically and deploys.
5. Open **Settings → Networking → Generate Domain** for a public URL.

No environment variables are required for the demo build.

## Workflow

1. **Client profile** — one-time static info (name, DOB, salary, account types)
2. **Quarterly balances** — enter current IRA, brokerage, home value, liabilities, etc.
3. **Reports** — review automated math, generate SACS + TCC PDFs, download or export to Canva

## Notes

- Data is stored in memory (resets on server restart) — suitable for demo / 2-hour scope.
- Canva export: download the PDF and upload via **Canva → Upload → PDF**.
- PDF layouts follow PRD: SACS bubble diagram (Inflow / Outflow / Private Reserve) and TCC circle chart (retirement, non-retirement, trust, liabilities).
