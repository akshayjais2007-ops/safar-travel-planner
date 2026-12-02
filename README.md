# SAFAR — Your Smart Travel Planner

*"Your Budget. Your Interests. Your Perfect Day."*

SAFAR is a full-stack Indian day-trip planning web application styled in a **Swiss-Brutalist Editorial** design system with deterministic `₹` ledger verification, OpenStreetMap geocoding, realistic Indian transit feasibility rules, and full user authentication.

## Architecture

- **Frontend (`frontend/`):** Vite + React 18 + TypeScript + Tailwind CSS + GSAP (`SafarMasonryGallery`) + Leaflet + OpenStreetMap + `lucide-react`.
- **Backend (`backend/`):** Python FastAPI + SQLite (`safar.db`), `bcrypt` + `PyJWT` `HttpOnly` cookie authentication, OpenStreetMap Nominatim geocoding with SQLite caching, and LLM integration (`gemini`, `openai`, `openrouter`, `anthropic`) via `.env`.
- **Single-Server Parity:** Built `frontend/dist` is mounted directly by FastAPI so `http://127.0.0.1:8000` serves the entire React app and API seamlessly.

## Setup & Run

1. **Backend environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   cp .env.example .env
   ```
   Configure `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`, and `JWT_SECRET` in `.env` (if `LLM_API_KEY` is omitted, SAFAR runs cleanly using its curated Indian city engine and labels plans as `DEMO ENGINE`).

2. **Build frontend & run single-server production mode:**
   ```bash
   cd frontend
   npm install
   npm run build
   cd ..
   .venv/bin/uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```
   Open `http://127.0.0.1:8000`.

3. **Frontend hot-reload dev mode (optional):**
   Run FastAPI on `:8000` and `cd frontend && npm run dev` on `:5173` (Vite proxies `/api` to `http://127.0.0.1:8000`).

## Running Tests

```bash
.venv/bin/pytest tests/test_api.py -v
```
