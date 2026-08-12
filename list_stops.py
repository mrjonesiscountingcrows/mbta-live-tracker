"""
One-off helper: fetch the ordered list of stops for a route, using a
representative trip's stop_times ordering (via route_patterns -> a
representative trip -> stops in sequence).

Usage:
    python list_stops.py --route Green-B --direction 0
"""

import argparse
import os

import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE = "https://api-v3.mbta.com"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--route", required=True)
    parser.add_argument("--direction", type=int, default=0)
    args = parser.parse_args()

    api_key = os.getenv("MBTA_API_KEY")

    # Get a representative trip for this route + direction
    resp = requests.get(
        f"{API_BASE}/trips",
        params={
            "filter[route]": args.route,
            "filter[direction_id]": args.direction,
            "page[limit]": 1,
        },
        headers={"x-api-key": api_key},
        timeout=10,
    )
    resp.raise_for_status()
    trips = resp.json()["data"]
    if not trips:
        print("No trips found for that route/direction.")
        return
    trip_id = trips[0]["id"]

    # Get that trip's stops in order via /schedules, which supports
    # filtering by trip and gives us stop_sequence to sort on.
    resp = requests.get(
        f"{API_BASE}/schedules",
        params={
            "filter[trip]": trip_id,
            "include": "stop",
        },
        headers={"x-api-key": api_key},
        timeout=10,
    )
    resp.raise_for_status()
    body = resp.json()

    stops_by_id = {
        item["id"]: item["attributes"]["name"]
        for item in body.get("included", [])
        if item["type"] == "stop"
    }
    parent_by_id = {
        item["id"]: (item["relationships"].get("parent_station", {}).get("data") or {}).get("id")
        for item in body.get("included", [])
        if item["type"] == "stop"
    }

    schedules = sorted(body["data"], key=lambda s: s["attributes"]["stop_sequence"])

    print(f"{args.route} (direction {args.direction}), trip {trip_id}:\n")
    for sched in schedules:
        stop_id = sched["relationships"]["stop"]["data"]["id"]
        parent_id = parent_by_id.get(stop_id) or stop_id
        name = stops_by_id.get(stop_id, "?")
        print(f"  {parent_id:<20} {name}")


if __name__ == "__main__":
    main()
