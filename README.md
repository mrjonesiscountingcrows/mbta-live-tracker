# MBTA Live Tracker

A personal project to visualize MBTA train positions in real time, inspired by
schematic transit-map trackers like [traintrackr.io](https://www.traintrackr.io/).

## Phase 1 (current): API prototype

`fetch_vehicles.py` polls the MBTA v3 API for live vehicle positions on a given
route and prints them to the terminal. This is just to get comfortable with the
API shape before building any visualization.

## Setup

1. Create a virtual environment and install dependencies:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and paste in your MBTA API key:

   ```bash
   cp .env.example .env
   ```

3. Run the prototype:

   ```bash
   python fetch_vehicles.py --route Red
   ```

## Roadmap

- [x] Phase 1: Terminal prototype pulling live vehicle data
- [ ] Phase 2: Flask backend + SVG schematic map (desktop web app)
- [ ] Phase 3: Station predictions panel, alerts
- [ ] Phase 4: PWA for phone (add-to-homescreen)
- [ ] Phase 5 (stretch): Physical LED board
