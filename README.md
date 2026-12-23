# ReplyBridge — Reply Recommender (Basic Demo)

A lightweight, interactive dual-mode demo built with React + FastAPI + `sentence-transformers`:

- **AAC & Assistive Mode** — Record what the **other person** says (mic or text), see detected tone/intent, get big one-tap replies to speak aloud (keys `1`–`5`), use instant **Quick Needs**, and surface personalized answers from the **Demo Profile (RAG)**.
- **Everyday Speaker Mode** — Switch tabs to preview **Meeting & Interview Co-Pilot**, **Networking Wingman**, and **Language Learner** (with Casual / Polite / Formal tiers and phonetic guides).

## Run locally

Terminal 1 (backend):

```powershell
cd reply-recommender
.venv\Scripts\activate
uvicorn app:app --app-dir backend
```

Terminal 2 (frontend):

```powershell
cd reply-recommender\frontend
npm run dev
```

Open http://localhost:5173

## Key files

- `backend/knowledge.py` — Curated mode packs, tone/intent analyzer, and default demo profile
- `backend/recommender.py` — Loads & caches **9,789** English pairs from `willwade/AACConversations` + `all-MiniLM-L6-v2` semantic search + personal profile RAG
- `backend/app.py` — FastAPI endpoints (`/api/status`, `/api/suggest`, `/api/scenarios`, `/api/conversations/random`, `/api/profile`, `/api/feedback`)
- `frontend/src/App.jsx` — Clean dual-mode demo UI with speech recognition & text-to-speech
