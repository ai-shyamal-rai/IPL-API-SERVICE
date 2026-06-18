# IPL API Service

A Flask-based REST API service that provides IPL (Indian Premier League) cricket data — team information, head-to-head records, and player statistics — accessible via simple URL endpoints.

## ✨ Features

- **Teams API** — Get a list of all IPL teams.
- **Team vs Team API** — Get historical head-to-head match data between two teams (powered by `ipl-matches.csv`).
- **Team Record API** — Get a specific team's overall record (via the `ipl1` cricket data library).
- **Batsman Record API** — Get batting statistics for a specific player.
- **Bowling Record API** — Get bowling statistics for a specific player.
- **Team vs Team (Live/Extended) API** — Get extended team vs team comparison data via `ipl1`.

## 🛠️ Tech Stack

- **Backend Framework:** Flask
- **Language:** Python
- **Data Sources:**
  - `ipl-matches.csv` — static historical match dataset
  - `ipl1` (cricket data library) — team and player statistics
- **Package Management:** [uv](https://github.com/astral-sh/uv) (`pyproject.toml`, `uv.lock`) and/or `pip` (`requirements.txt`)

## 📁 Project Structure

```
ipl-api-service/
├── app.py                  # Main Flask application — all API routes
├── ipl.py                  # Logic for teams & team-vs-team APIs (uses ipl-matches.csv)
├── ipl1.py                # Logic for team/batsman/bowler record APIs
├── resources/
│   ├── ipl-matches.csv     # Historical IPL match dataset
│   └── ipl_api_service_Project_Data_Analysis...  # Data analysis notebook/file
├── pyproject.toml          # Project metadata and dependencies
├── uv.lock                  # Locked dependency versions
├── requirements.txt        # Project dependencies (pip-based installs)
└── .env                      # Environment variables / config
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) installed (or use `pip` with `requirements.txt`)

### Installation

**Using uv:**
```bash
git clone https://github.com/ai-shyamal-rai/ipl-api-service.git
cd ipl-api-service
uv sync
```

**Using pip:**
```bash
git clone https://github.com/ai-shyamal-rai/ipl-api-service.git
cd ipl-api-service
pip install -r requirements.txt
```

### Running the App

**Using uv:**
```bash
uv run app.py
```

**Using pip/venv:**
```bash
python app.py
```

The server will start at: **`http://127.0.0.1:5000`**

> ⚠️ Make sure `resources/ipl-matches.csv` exists at the expected path before running — the app reads this file for match data and will throw a `FileNotFoundError` if it's missing.

## 📊 API Usage

Once the server is running, open these URLs directly in your browser (or call them from any HTTP client like Postman/curl).

For endpoints that need input, type the value **after the `=` sign** in the URL, replacing the example with what you actually want:

- **`/api/teamvteam`** → add `?team1=<team name>&team2=<team name>` at the end of the URL. Example: typing `Mumbai Indians` for `team1` and `Chennai Super Kings` for `team2` gets you that head-to-head record.
- **`/api/team-record`** → add `?team=<team name>` at the end of the URL. Type the exact team name you want the record for.
- **`/api/batsman-record`** → add `?batsman=<player name>` at the end of the URL. Type the batsman's name you want stats for.
- **`/api/bowling-record`** → add `?bowler=<player name>` at the end of the URL. Type the bowler's name you want stats for.
- **`/api/team-vs-team`** → add `?team1=<team name>&team2=<team name>` at the end of the URL, same as `teamvteam` above.

> 📝 Note: Team and player names must be typed exactly as they appear in the underlying dataset/`ipl1` library (correct spelling, official team names). If a name doesn't match, the API may return an empty or error response.

| Endpoint | Method | Description | Example URL |
|---|---|---|---|
| `/` | GET | Health check — returns "Hello World!" | `http://127.0.0.1:5000/` |
| `/api/teams` | GET | List all IPL teams | `http://127.0.0.1:5000/api/teams` |
| `/api/teamvteam` | GET | Head-to-head record between two teams (query params: `team1`, `team2`) | `http://127.0.0.1:5000/api/teamvteam?team1=Mumbai Indians&team2=Chennai Super Kings` |
| `/api/team-record` | GET | Get a team's overall record (query param: `team`) | `http://127.0.0.1:5000/api/team-record?team=Mumbai Indians` |
| `/api/batsman-record` | GET | Get a batsman's stats (query param: `batsman`) | `http://127.0.0.1:5000/api/batsman-record?batsman=Virat Kohli` |
| `/api/bowling-record` | GET | Get a bowler's stats (query param: `bowler`) | `http://127.0.0.1:5000/api/bowling-record?bowler=Jasprit Bumrah` |
| `/api/team-vs-team` | GET | Extended team vs team comparison (query params: `team1`, `team2`) | `http://127.0.0.1:5000/api/team-vs-team?team1=Mumbai Indians&team2=Chennai Super Kings` |

> 💡 Tip: When a team or player name has spaces, your browser will usually handle the encoding automatically, but if calling via code/curl, URL-encode spaces as `%20` or `+`.

## 🗺️ Roadmap

- [ ] Add input validation and error handling for invalid team/player names
- [ ] Add caching for `ipl1` API calls to reduce latency
- [ ] Add Swagger/OpenAPI documentation for the endpoints
- [ ] Deploy to a cloud platform (Render, Railway, etc.)

## 📄 License

This project is licensed under the MIT License — feel free to use and modify it.

## 🙋 Author

Built by [Shyamal Rai](https://github.com/ai-shyamal-rai).