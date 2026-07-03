"""
Phase 1 prototype: poll the MBTA v3 API for live vehicle positions on a
given route and print them to the terminal.

This script exists purely to get comfortable with the shape of the MBTA
API response (JSON:API format) before building any visualization on top
of it. Nothing here is meant to be the "final" architecture.

Usage:
    python fetch_vehicles.py --route Red
    python fetch_vehicles.py --route Orange --interval 10
"""

import argparse
import os
import sys
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE = "https://api-v3.mbta.com"


def get_api_key() -> str:
    key = os.getenv("MBTA_API_KEY")
    if not key:
        print(
            "No MBTA_API_KEY found. Copy .env.example to .env and add your key.",
            file=sys.stderr,
        )
        sys.exit(1)
    return key


def get_direction_labels(route_id: str, api_key: str) -> list[str]:
    """Fetch human-readable direction names for a route, e.g. ['South', 'North']."""
    resp = requests.get(
        f"{API_BASE}/routes/{route_id}",
        headers={"x-api-key": api_key},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()["data"]
    return data["attributes"]["direction_destinations"]


def get_vehicles(route_id: str, api_key: str) -> list[dict]:
    """Fetch current vehicle positions for a route, with stop names included."""
    resp = requests.get(
        f"{API_BASE}/vehicles",
        params={
            "filter[route]": route_id,
            "include": "stop",
        },
        headers={"x-api-key": api_key},
        timeout=10,
    )
    resp.raise_for_status()
    body = resp.json()

    # Build a lookup of included stops by id, since JSON:API returns
    # relationships separately from the main data.
    stops_by_id = {
        item["id"]: item["attributes"]["name"]
        for item in body.get("included", [])
        if item["type"] == "stop"
    }

    vehicles = []
    for item in body["data"]:
        attrs = item["attributes"]
        stop_rel = item["relationships"].get("stop", {}).get("data")
        stop_name = stops_by_id.get(stop_rel["id"]) if stop_rel else "Unknown"

        vehicles.append(
            {
                "id": item["id"],
                "label": attrs.get("label"),
                "direction_id": attrs.get("direction_id"),
                "current_status": attrs.get("current_status"),
                "stop": stop_name,
                "updated_at": attrs.get("updated_at"),
            }
        )
    return vehicles


def print_snapshot(route_id: str, direction_labels: list[str], vehicles: list[dict]) -> None:
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"\n[{timestamp}] {route_id} Line — {len(vehicles)} vehicle(s) active")
    print("-" * 60)

    if not vehicles:
        print("  (no vehicles currently reporting)")
        return

    status_labels = {
        "INCOMING_AT": "arriving at",
        "STOPPED_AT": "stopped at",
        "IN_TRANSIT_TO": "en route to",
    }

    for v in vehicles:
        direction = direction_labels[v["direction_id"]] if v["direction_id"] is not None else "?"
        status = status_labels.get(v["current_status"], v["current_status"])
        print(f"  Train {v['label'] or v['id']:<6} → {direction:<8} | {status} {v['stop']}")


def main():
    parser = argparse.ArgumentParser(description="Poll live MBTA vehicle positions.")
    parser.add_argument("--route", default="Red", help="Route ID, e.g. Red, Orange, Blue")
    parser.add_argument("--interval", type=int, default=15, help="Seconds between polls")
    args = parser.parse_args()

    api_key = get_api_key()

    try:
        direction_labels = get_direction_labels(args.route, api_key)
    except requests.HTTPError as e:
        print(f"Could not look up route '{args.route}': {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Tracking {args.route} Line — directions: {direction_labels}")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            try:
                vehicles = get_vehicles(args.route, api_key)
                print_snapshot(args.route, direction_labels, vehicles)
            except requests.HTTPError as e:
                print(f"Request failed: {e}", file=sys.stderr)
            except requests.RequestException as e:
                print(f"Network error: {e}", file=sys.stderr)

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
