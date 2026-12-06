# Sportify AI – Your All-in-One Sports Assistant

Sportify AI is a modern, responsive, AI-powered global sports chatbot and live sports hub built with **Flask**, **Google Gemini API (`google-genai`)**, **SQLite / PostgreSQL**, and multi-provider live sports APIs.

---

## Features

- **18 World Sports Covered**: Cricket, Football, Basketball, Volleyball, Kabaddi, Badminton, Tennis, Hockey, Athletics, Formula 1, Chess, Baseball, Rugby, Wrestling, Boxing, Swimming, Olympics, and Esports.
- **Google Gemini AI Chatbot**:
  - Understands natural language in **English** and **Kannada (ಕನ್ನಡ)**.
  - Explains rules, strategies, tournament histories, records, and player stats.
  - Strict anti-hallucination instructions: avoids fabricating statistics and clearly states when live or post-cutoff information is unavailable.
  - Automatically grounds live-score and standings questions with real-time sports API snapshots.
- **Live Sports Hub**:
  - **Keyless real-time feeds** out of the box via ESPN Public Scoreboard/Standings APIs, Jolpica F1 API, Chess.com Public API, Lichess TV API, and TheSportsDB.
  - Optional API key support for CricketData (`CRICAPI_KEY`), Football-Data (`FOOTBALL_DATA_API_KEY`), and PandaScore (`PANDASCORE_API_KEY`).
- **Interactive UI**:
  - Dark navy & black glassmorphism theme with electric blue & green accents.
  - Sports categories explorer with detailed rules, legends, records, and tournaments modals.
  - Left sidebar with sports filtering, language toggle (`Auto` / `English` / `ಕನ್ನಡ`), New Chat, Clear Conversation, persistent Chat History, Copy Response, and Login / Signup.

---

## Project Structure

```text
sports chatbot/
├── app.py                          # Application entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── backend/
│   ├── __init__.py                 # Flask app factory & error handlers
│   ├── config.py                   # Environment-based config loader
│   ├── database.py                 # Dual SQLite / PostgreSQL repository
│   ├── auth.py                     # Session auth & password hashing
│   ├── data/
│   │   └── sports_catalog.py       # Encyclopedia data for all 18 sports
│   ├── routes/
│   │   ├── main.py                 # Homepage & /api/health
│   │   ├── chat.py                 # Chat, history, clear, delete endpoints
│   │   └── sports.py               # Catalog, live scores, standings & search
│   └── services/
│       ├── gemini_service.py       # Google Gemini SDK integration (EN & KN)
│       └── sports_api.py           # Live multi-API aggregation & TTL cache
├── frontend/
│   ├── templates/
│   │   └── index.html              # Responsive HTML5 UI
│   └── static/
│       ├── css/style.css           # Glassmorphic navy/black styles
│       ├── js/app.js               # Core UI, auth modal, safe Markdown
│       ├── js/sports.js            # 18 sports grid, dossier modal & live hub
│       ├── js/chat.js              # Chat interface, history & language UX
│       └── img/logo.svg            # Sportify AI emblem
└── tests/
    ├── test_api.py                 # Flask API, DB & auth integration tests
    └── test_sports_service.py      # Sports normalization & caching tests
```

---

## Local Setup Instructions

### 1. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

*(Note: If Windows Application Control blocks `pip.exe`, run `python -m pip install -r requirements.txt` directly using `python -m pip`.)*

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env`:
```powershell
Copy-Item .env.example .env
```

Edit `.env` and add your **Google Gemini API Key** (get one at [Google AI Studio](https://aistudio.google.com/apikey)):
```env
GEMINI_API_KEY=your_actual_gemini_api_key
SECRET_KEY=replace-with-a-random-secret-key
```

#### Optional Database Configuration (SQLite vs PostgreSQL)
- **SQLite (Default)**: Leave `DATABASE_URL` empty. Sportify AI automatically creates `instance/sportify.db`.
- **PostgreSQL**: Set `DATABASE_URL` in `.env`, for example:
  ```env
  DATABASE_URL=postgresql://postgres:password@localhost:5432/sportify_ai
  ```

#### Optional Live Sports API Keys
Keyless live feeds (Football, Basketball, F1, Tennis, Chess, Baseball, Hockey, TheSportsDB) work automatically without extra keys. To enable expanded live feeds for Cricket or Esports, optionally add:
- `CRICAPI_KEY` ([CricketData.org](https://cricketdata.org/))
- `PANDASCORE_API_KEY` ([PandaScore](https://pandascore.co/))
- `FOOTBALL_DATA_API_KEY` ([football-data.org](https://www.football-data.org/))

### 3. Run the Application

```powershell
.\.venv\Scripts\python.exe app.py
```

Open your browser to **http://localhost:5000**.

---

## Running Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

---

## Deploying to the Cloud (Render / Railway)

> **Note:** Streamlit Community Cloud only serves Streamlit (`st.*`) scripts on port `8501` and runs entrypoints inside a worker thread—it cannot host a Flask + REST API server.

Deploy this repository as a **Python Web Service** on **Render** or **Railway**:
1. Connect `https://github.com/kashinathbaragi62-sys/SportsGPT`.
2. Build command: `pip install -r requirements.txt`
3. Start command (also defined in `Procfile`):
   ```bash
   gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4
   ```
4. Add environment variables in the dashboard:
   - `GEMINI_API_KEY` (required)
   - `SECRET_KEY` (long random string)
   - `FLASK_ENV=production`
   - `DATABASE_URL` (optional PostgreSQL URL; defaults to SQLite if unset)

