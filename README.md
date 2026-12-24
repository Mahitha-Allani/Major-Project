# ReplyBridge — Reply Recommender (Basic Demo)

A lightweight, interactive dual-mode demo built with React + FastAPI + `sentence-transformers`:

- **AAC & Assistive Mode** — Record what the **other person** says (mic or text), see detected tone/intent, get big one-tap replies to speak aloud (keys `1`–`5`), use instant **Quick Needs**, and surface personalized answers from the **Demo Profile (RAG)**.
- **Everyday Speaker Mode** — Switch tabs to preview **Meeting & Interview Co-Pilot**, **Networking Wingman**, and **Language Learner** (with Casual / Polite / Formal tiers and phonetic guides).

## Datasets & Models Used (Hugging Face)

| Type | Name | License | Link |
| --- | --- | --- | --- |
| **Dataset** | `willwade/AACConversations` (simulated AAC conversations; 68,819 total rows → 9,789 clean English partner/reply pairs indexed) | CC BY 4.0 | https://huggingface.co/datasets/willwade/AACConversations |
| **Embedding Model** | `sentence-transformers/all-MiniLM-L6-v2` (semantic similarity matching & personal profile RAG) | Apache 2.0 | https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 |

> **Why aren't the dataset files inside this Git repo?**
> Raw dataset files are downloaded from Hugging Face into your local cache (`~/.cache/huggingface/`), and generated embedding caches (`backend/data/aac_pairs_cache.json` and `backend/data/aac_embeddings_cache.npy`) are excluded by `.gitignore`. They rebuild automatically the first time you start the backend.
>
> **Note:** The **Meeting & Interview**, **Networking**, and **Language Learner** modes use curated starter packs inside `backend/knowledge.py` matched semantically with `all-MiniLM-L6-v2` (along with the default profile in `backend/data/profile.json`).

## Collaborator Setup (Fresh Clone)

### 1. Backend setup

From the repository root (`Major-Project`):

```powershell
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Get access to the Hugging Face dataset

1. Create/sign in to a free account at https://huggingface.co
2. Open https://huggingface.co/datasets/willwade/AACConversations and accept the dataset terms if prompted.
3. Log in from your terminal (paste a **Read** access token from https://huggingface.co/settings/tokens):

```powershell
hf auth login
```

*(Make sure `.venv` is activated so the `hf` command is found. Alternatively, set the `HF_TOKEN` environment variable.)*

### 3. Start the backend

```powershell
uvicorn app:app --app-dir backend
```

The first startup downloads `willwade/AACConversations` + `all-MiniLM-L6-v2`, encodes the **9,789** English pairs, and saves them to `backend/data/` so later restarts are fast.

### 4. Start the frontend (in a second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 (or the URL shown by Vite).

## Key files

- `backend/knowledge.py` — Curated mode packs, tone/intent analyzer, and default demo profile
- `backend/recommender.py` — Loads & caches English pairs from `willwade/AACConversations` + `all-MiniLM-L6-v2` semantic search + personal profile RAG
- `backend/data/profile.json` — Editable caregiver/personal RAG profile (drinks, food, routine, emergency contact)
- `backend/app.py` — FastAPI endpoints (`/api/status`, `/api/suggest`, `/api/scenarios`, `/api/conversations/random`, `/api/profile`, `/api/feedback`)
- `frontend/src/App.jsx` — Clean dual-mode demo UI with speech recognition & text-to-speech
