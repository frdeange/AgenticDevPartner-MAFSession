# Level 4 — End to end

The closing demo is a full multi-agent application, kept in its own repository:

**[frdeange/MAFExampleHolidaysApp](https://github.com/frdeange/MAFExampleHolidaysApp)** — *Travel Concierge*

It is shown in two acts:

- **Act 1 — Behind the scenes:** five agents run one after another in the Agent Framework DevUI, each calling its own MCP server (flights, weather, activities) live.
- **Act 2 — The audience app:** a Tinder-style swipe frontend (Vite + React). You swipe on travel vibes, the concierge proposes a destination, you swipe to confirm, and the specialists build the full trip.

```
trip_concierge ─▶ flights_agent ─▶ weather_agent ─▶ activities_agent ─▶ trip_planner
```

`03-workflows/03_concurrent_travel.py` in this repo is a minimal version of that chain, used as a bridge into this app.

## Run

```bash
# Act 2 (MCP servers + API + frontend)
docker compose up --build

# Act 1 (DevUI) — on your machine
pip install -r backend/requirements.txt
python backend/main.py   # DevUI at http://localhost:8000
```

See the app's own README for full details.
