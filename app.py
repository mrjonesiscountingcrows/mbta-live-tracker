"""
Flask backend, generalized to serve any registered line. Add a new line
by creating its data file (see red_line.py, orange_line.py, or
green_line.py as templates) and adding it to LINES below.
"""

import os

import requests
from dotenv import load_dotenv
from flask import Flask, abort, jsonify, redirect, render_template, request, send_from_directory, url_for

from map_data.blue_line import BLUE
from map_data.green_line import GREEN
from map_data.orange_line import ORANGE
from map_data.red_line import RED

load_dotenv()

app = Flask(__name__)

API_BASE = "https://api-v3.mbta.com"
API_KEY = os.getenv("MBTA_API_KEY")

LINES = {"Red": RED, "Orange": ORANGE, "Blue": BLUE, "Green": GREEN}

# Rough average character width for the station-label font (see
# static/css/style.css .station text font-size). Used only to estimate
# how much room a label needs so the map's viewBox can be sized to fit
# every label without guessing a fixed canvas size by hand.
CHAR_WIDTH_PX = 8.5
LABEL_GAP_PX = 8
PADDING_PX = 30


def compute_viewbox(line, segments):
    min_x = min_y = float("inf")
    max_x = max_y = float("-inf")

    for seg in segments.values():
        for stop_id, name, x, y in seg["stations"]:
            text_width = len(name) * CHAR_WIDTH_PX
            if line.is_left_label(stop_id):
                label_edge = x - LABEL_GAP_PX - text_width
            else:
                label_edge = x + LABEL_GAP_PX + text_width

            min_x = min(min_x, x, label_edge)
            max_x = max(max_x, x, label_edge)
            min_y = min(min_y, y)
            max_y = max(max_y, y)

    min_x -= PADDING_PX
    min_y -= PADDING_PX
    vb_width  = round((max_x - min_x) + PADDING_PX)
    vb_height = round((max_y - min_y) + PADDING_PX)

    # Render at 1:1 scale: SVG pixel dimensions == viewBox units.
    # Fonts, arrows, and dots are always the same physical size on every
    # line. Longer lines are simply taller -- the user scrolls.
    viewbox = f"{min_x} {min_y} {vb_width} {vb_height}"
    return viewbox, vb_width, vb_height


@app.route("/")
def home():
    return redirect(url_for("show_line", route_id="Red"))


@app.route("/line/<route_id>")
def show_line(route_id):
    line = LINES.get(route_id)
    if not line:
        abort(404)

    default_branch = line.branch_options[0][0] if line.branch_options else "all"
    branch_key = request.args.get("branch", default_branch)
    display_segments = line.segments_for_branch(branch_key) if line.branch_options else line.segments

    segment_points = {name: line.segment_draw_points(name) for name in display_segments}

    all_stations = [
        (stop_id, name, x, y, line.is_left_label(stop_id))
        for seg in display_segments.values()
        for stop_id, name, x, y in seg["stations"]
    ]

    viewbox, svg_width, svg_height = compute_viewbox(line, display_segments)

    return render_template(
        "index.html",
        route_id=route_id,
        color=line.color,
        segment_points=segment_points,
        all_stations=all_stations,
        viewbox=viewbox,
        svg_width=svg_width,
        svg_height=svg_height,
        line_ids=list(LINES.keys()),
        branch_options=line.branch_options,
        current_branch=branch_key,
    )


GREEN_BRANCH_ROUTE_FILTERS = {"b": ["Green-B"], "c": ["Green-C"], "d": ["Green-D"], "e": ["Green-E"]}


@app.route("/api/vehicles/<route_id>")
def api_vehicles(route_id):
    line = LINES.get(route_id)
    if not line:
        abort(404)

    branch_key = request.args.get("branch", "all")

    if route_id == "Green":
        route_filters = GREEN_BRANCH_ROUTE_FILTERS.get(branch_key, ["Green-B", "Green-C", "Green-D", "Green-E"])
        display_segments = line.segments_for_branch(branch_key)
    else:
        route_filters = [route_id]
        display_segments = line.segments

    displayed_stop_ids = {
        stop_id for seg in display_segments.values() for stop_id, _name, _x, _y in seg["stations"]
    }

    vehicles = []
    for route_filter in route_filters:
        resp = requests.get(
            f"{API_BASE}/vehicles",
            params={"filter[route]": route_filter, "include": "stop"},
            headers={"x-api-key": API_KEY},
            timeout=10,
        )
        resp.raise_for_status()
        body = resp.json()

        parent_of = {}
        for inc in body.get("included", []):
            if inc["type"] == "stop":
                parent_rel = inc["relationships"].get("parent_station", {}).get("data")
                parent_of[inc["id"]] = parent_rel["id"] if parent_rel else inc["id"]

        for item in body["data"]:
            attrs = item["attributes"]
            stop_rel = item["relationships"].get("stop", {}).get("data")
            if not stop_rel:
                continue

            station_id = parent_of.get(stop_rel["id"], stop_rel["id"])
            if station_id not in displayed_stop_ids:
                continue  # e.g. a train on a different Green branch than the one currently shown

            direction_id = attrs.get("direction_id")
            status = attrs.get("current_status")
            position = line.interpolate(station_id, direction_id, status)
            if position is None:
                continue

            vehicles.append(
                {
                    "id": item["id"],
                    "label": attrs.get("label"),
                    "direction_id": direction_id,
                    "status": status,
                    "x": position[0],
                    "y": position[1],
                    "angle": position[2],
                }
            )

    return jsonify(vehicles)

@app.route("/manifest.json")
def manifest():
    return send_from_directory("static", "manifest.json")


@app.route("/sw.js")
def service_worker():
    response = send_from_directory("static", "sw.js")
    response.headers["Service-Worker-Allowed"] = "/"
    return response

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=5000)
