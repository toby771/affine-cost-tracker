import csv

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR / "subnet_cost_history.csv"

EST = ZoneInfo("America/New_York")

app = FastAPI(
    title="Affine Burn Price dashboard"
)

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)

def load_burn_prices():
    """Read historical burn prices from CSV."""

    data = []

    if not CSV_FILE.exists():
        return data

    with CSV_FILE.open("r", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            try:
                timestamp = datetime.fromisoformat(
                    row["timestamp"]
                )

                # Preserve the timestamp's timezone.
                if timestamp.tzinfo is None:
                    timestamp = timestamp.replace(tzinfo=EST)

                data.append({
                    "timestamp": timestamp.isoformat(),
                    "commitment_burn": float(
                        row["commitment_burn"]
                    ),
                    "registration_cost": float(
                        row["miner_registration_cost"]
                    ),
                })

            except (ValueError, KeyError):
                continue

    return data

@app.get("/")
async def dashboard(request: Request):

    data = load_burn_prices()

    latest = data[-1] if data else None

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "latest": latest,
            "netuid": 120,
        }
    )

@app.get("/api/burn-prices")
async def burn_prices():
    data = load_burn_prices()

    return JSONResponse({
        "netuid": 120,
        "count": len(data),
        "data": data,
    })