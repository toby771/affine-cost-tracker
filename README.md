# Affine Burn Price Dashboard

A real-time monitoring dashboard for **Bittensor Subnet 120 (Affine)**. Track commitment burn prices and miner registration costs, collect historical data, and visualize price movements through an interactive web dashboard.

## Overview

The project consists of two independent Python services:

- **Burn Price Monitor:** Executes Bittensor CLI commands periodically and records burn prices in CSV.
- **Web Dashboard:** Uses FastAPI, Jinja2, and Chart.js to visualize historical burn-price data.

## Features

- Real-time commitment burn price monitoring.
- Subnet miner registration cost monitoring.
- Automatic data collection every 60 seconds.
- Historical price storage using CSV.
- Interactive Chart.js visualization.
- Latest price indicators.
- Nine-decimal price precision.
- Automatic dashboard refresh.
- EST/EDT timezone support.
- Background process management using PM2.

## Architecture

```text
                    Bittensor CLI
                          |
              +-----------+-----------+
              |                       |
       Commitment Burn        Registration Cost
              |                       |
              +-----------+-----------+
                          |
                 Burn Price Monitor
                          |
                          v
                subnet_cost_history.csv
                          |
                          v
                    FastAPI API
                          |
                          v
                  Jinja2 Templates
                          |
                          v
                 Chart.js Dashboard
```

## Project Structure

```text
affine-work/
│
├── burn_price_monitor.py
├── web_app.py
├── subnet_cost_history.csv
│
├── templates/
│   └── index.html
│
├── subnet_cost.png
│
├── requirements.txt
└── README.md
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and monitoring |
| Bittensor CLI | Retrieve subnet burn prices |
| FastAPI | Web backend and API |
| Jinja2 | HTML template rendering |
| Chart.js | Interactive price visualization |
| Matplotlib | PNG graph generation |
| CSV | Historical data storage |
| PM2 | Process management |

## Configuration

Default monitoring configuration:

| Parameter | Value |
|---|---|
| Network UID | 120 |
| Subnet | Affine |
| Channel | 1 |
| Mechanism ID | 0 |
| Collection interval | 60 seconds |
| Timezone | America/New_York |
| Price precision | 9 decimal places |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/affine-burn-dashboard.git

cd affine-burn-dashboard
```

### 2. Create virtual environment

```bash
python -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install matplotlib fastapi uvicorn jinja2
```

### 4. Install and configure Bittensor CLI

Ensure `btcli` is installed and configured, and that your environment has access to the Bittensor network.

Verify:

```bash
btcli subnets show 120
```

## Running the Application

### 1. Start the burn-price monitor

```bash
python burn_price_monitor.py
```

The monitor periodically executes:

```bash
btcli commitments price \
    --netuid 120 \
    --channel 1 \
    --mechid 0
```

And:

```bash
btcli subnets show 120
```

Both burn values are extracted and saved to:

```text
subnet_cost_history.csv
```

### 2. Start the FastAPI dashboard

```bash
uvicorn web_app:app --host 0.0.0.0 --port 8000
```

Open the dashboard:

```text
http://localhost:8000
```

### 3. API endpoint

Historical burn-price data:

```text
GET /api/burn-prices
```

Example response:

```json
{
    "netuid": 120,
    "count": 2,
    "data": [
        {
            "timestamp": "2026-12-22T18:00:00-05:00",
            "commitment_burn": 0.535727120,
            "registration_cost": 0.111537126
        }
    ]
}
```

## PM2 Process Management

Run both services in the background.

### Start monitoring service

```bash
pm2 start burn_price_monitor.py \
    --name burn-price-monitor \
    --interpreter "$(pwd)/.venv/bin/python"
```

### Start web service

```bash
pm2 start .venv/bin/uvicorn \
    --name affine-burn-web \
    --interpreter none \
    -- web_app:app --host 0.0.0.0 --port 8000
```

### Useful commands

```bash
pm2 status

pm2 logs burn-price-monitor

pm2 logs affine-burn-web

pm2 restart burn-price-monitor

pm2 restart affine-burn-web

pm2 save
```

## Data Storage

Historical data is stored in CSV format.

| Column | Description |
|---|---|
| timestamp | Collection timestamp |
| commitment_burn | Commitment channel burn price |
| miner_registration_cost | Subnet miner registration cost |

The monitor appends new records every 60 seconds.

## Timezone

The project uses:

```python
from zoneinfo import ZoneInfo

EST = ZoneInfo("America/New_York")
```

This automatically handles Eastern Standard Time (EST) and Eastern Daylight Time (EDT).

## Future Improvements

- [ ] Historical time-range filters (1H, 6H, 24H, 7D, All).
- [ ] Minimum, maximum, and average price statistics.
- [ ] Price-change and percentage-change analytics.
- [ ] Historical price comparison.
- [ ] Multiple subnet monitoring.
- [ ] WebSocket-based real-time updates.
- [ ] Database integration with SQLite or PostgreSQL.
- [ ] Dashboard authentication.

## License

MIT License.

---

**Built for monitoring and analyzing Bittensor Subnet 120 (Affine) economics.**