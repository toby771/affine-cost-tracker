import subprocess
import re
import csv
import time

from zoneinfo import ZoneInfo

from datetime import datetime
EST = ZoneInfo("America/New_York")

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from matplotlib.ticker import FormatStrFormatter
from matplotlib.ticker import MaxNLocator

# Configuration
NETUID = 120
CHANNEL = 1
MECHID = 0

INTERVAL = 60

CSV_FILE = Path("subnet_cost_history.csv")
GRAPH_FILE = Path("subnet_cost.png")

def run_command(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )

    return result.stdout

def get_commitment_burn():
    """Execute btcli and extract the current burn price."""

    output = run_command([
        "btcli",
        "commitments",
        "price",
        "--netuid", str(NETUID),
        "--channel", str(CHANNEL),
        "--mechid", str(MECHID),
    ])

    match = re.search(
        r"^\s*burn\s+τ?([0-9]+(?:\.[0-9]+)?)\s*$",
        output,
        re.MULTILINE,
    )

    if not match:
        raise ValueError("Commitment burn not found")

    return float(match.group(1))

def get_miner_registration_cost():
    """Get subnet miner registration cost."""

    output = run_command([
        "btcli", "subnets", "show", str(NETUID)
    ])

    match = re.search(
        r"^\s*burn\s+τ?([0-9]+(?:\.[0-9]+)?)\s*$",
        output,
        re.MULTILINE,
    )

    if not match:
        raise ValueError("Miner registration burn not found")

    return float(match.group(1))


def save_data(timestamp, commitment_burn, registration_cost):
    """Append burn price to CSV."""

    file_exists = CSV_FILE.exists()

    with CSV_FILE.open("a", newline="") as f:
        writer = csv.writer(f)

        if not file_exists or CSV_FILE.stat().st_size == 0:
            writer.writerow([
                "timestamp",
                "commitment_burn",
                "miner_registration_cost",
            ])

        writer.writerow([
            timestamp.isoformat(),
            commitment_burn,
            registration_cost,
        ])

def update_labels(ax, timestamps, prices, color):
    for timestamp, price in zip(timestamps, prices):
        ax.annotate(
            f"{price:.3f}",
            (timestamp, price),
            textcoords="offset points",
            xytext=(0, 10),
            ha="center",
            fontsize=8,
            color=color,
        )


def main():

    print("Starting Subnet 120 cost monitor...")
    print(f"Timezone: {EST}")
    print(f"Update interval: {INTERVAL}s")
    print("-" * 55)

    timestamps = []
    commitment_prices = []
    registration_prices = []

    # Create graph window once
    plt.ion()

    fig, ax = plt.subplots(figsize=(13, 7))

    line1, = ax.plot(
        [],
        [],
        marker="o",
        linewidth=2,
        label="Commitment Burn",
    )

    line2, = ax.plot(
        [],
        [],
        marker="o",
        linewidth=2,
        label="Miner Registration Cost",
    )

    ax.set_title(f"Subnet {NETUID} (Affine) - Burn Prices")
    ax.set_xlabel("Time (EST/EDT)")
    ax.set_ylabel("Burn Price (τ)")
    ax.grid(True, alpha=0.3)
    ax.legend()

    ax.xaxis.set_major_formatter(
        mdates.DateFormatter("%m-%d %H:%M", tz=EST)
    )

    ax.yaxis.set_major_formatter(
        FormatStrFormatter('%.2f')
    )

    ax.yaxis.set_major_locator(
        MaxNLocator(nbins=15)
    )

    fig.autofmt_xdate()
    plt.tight_layout()

    # Display graph
    plt.show(block=False)

    while True:
        try:
            timestamp = datetime.now(EST)

            commitment = get_commitment_burn()
            registration = get_miner_registration_cost()

            timestamps.append(timestamp)
            commitment_prices.append(commitment)
            registration_prices.append(registration)

            save_data(
                timestamp,
                commitment,
                registration,
            )

            # Update graph
            line1.set_data(timestamps, commitment_prices)
            line2.set_data(timestamps, registration_prices)

            ax.relim()
            ax.autoscale_view()

            # Remove previous value labels
            for annotation in list(ax.texts):
                annotation.remove()

            # Display values
            update_labels(
                ax,
                timestamps[:-1],
                commitment_prices[:-1],
                "blue",
            )

            update_labels(
                ax,
                timestamps[:-1],
                registration_prices[:-1],
                "orange",
            )

            ax.annotate(
                f"τ{commitment_prices[-1]:.9f}",
                (timestamps[-1], commitment_prices[-1]),
                xytext=(10, 10),
                textcoords="offset points",
                fontsize=9,
                color="blue",
            )

            ax.annotate(
                f"τ{registration_prices[-1]:.9f}",
                (timestamps[-1], registration_prices[-1]),
                xytext=(10, -15),
                textcoords="offset points",
                fontsize=9,
                color="orange",
            )

            fig.canvas.draw_idle()
            plt.pause(0.1)

            # Save latest graph
            fig.savefig(GRAPH_FILE, dpi=150)

            print(
                f"[{timestamp:%Y-%m-%d %H:%M:%S %Z}]"
            )
            print(f"Commitment burn:       τ{commitment:.9f}")
            print(f"Miner registration:    τ{registration:.9f}")
            print("-" * 55)

        except KeyboardInterrupt:
            print("\nMonitor stopped.")
            break

        except Exception as e:
            print(f"Error: {e}")

        time.sleep(INTERVAL)

    plt.ioff()
    plt.close(fig)


if __name__ == "__main__":
    main()
