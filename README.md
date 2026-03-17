# 🎓 NIST AI University Helpdesk
### Multilingual Voice-Enabled RAG Chatbot — Runs Entirely on Localhost

---

## 📐 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React + Vite)                  │
│                                                                 │
│  ┌──────────┐  ┌───────────────┐  ┌───────────┐  ┌──────────┐ │
│  │  Chat UI  │  │ Language      │  │  Voice    │  │  Admin   │ │
│  │          │  │ Picker        │  │  Button   │  │  Panel   │ │
│  └────┬─────┘  └───────────────┘  └─────┬─────┘  └────┬─────┘ │
│       │  Text Input                      │ Web Speech   │      │
│       │◄────────────────────────────────┘  API          │      │
└───────┼─────────────────────────────────────────────────┼──────┘
        │ POST /api/chat                                   │ Admin APIs
        ▼                                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                     BACKEND (FastAPI / Python)                  │
│                                                                 │
│  ┌────────────┐    ┌──────────────┐    ┌────────────────────┐  │
│  │  Language  │    │ Translation  │    │   Query Logger     │  │
│  │  Detection │───►│ (en ⇄ lang) │    │   Feedback Store   │  │
│  │ (langdetect│    │(deep-transl.)│    │   (JSON files)     │  │
│  └─────┬──────┘    └──────┬───────┘    └────────────────────┘  │
│        │                  │                                     │
│        ▼                  ▼                                     │
│  ┌──────────────────────────────────┐                          │
│  │          RAG PIPELINE            │                          │
│  │                                  │                          │
│  │  1. Translate query → English    │                          │
│  │  2. Embed query (MiniLM)         │                          │
│  │  3. Vector search (ChromaDB)     │                          │
│  │  4. Build context prompt         │                          │
│  │  5. Claude LLM → answer          │                          │
│  │  6. Translate answer → user lang │                          │
│  └──────────────┬───────────────────┘                          │
│                 │                                               │
│  ┌──────────────▼──────────┐  ┌──────────────────────────┐    │
│  │    ChromaDB             │  │  Anthropic Claude API     │    │
│  │  (sentence-transformers │  │  (claude-sonnet-4-…)      │    │
│  │   all-MiniLM-L6-v2)     │  │                          │    │
│  └─────────────────────────┘  └──────────────────────────┘    │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Web Scraper (BeautifulSoup)                             │  │
│  │  Targets: admissions, courses, fees, placements,         │  │
│  │           hostel, faculty, departments, contact, etc.    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
nist-helpdesk/
├── README.md
├── setup_backend.sh          # one-shot backend setup
├── setup_frontend.sh         # one-shot frontend setup
│
├── backend/
│   ├── main.py               # FastAPI app + all API routes
│   ├── rag_pipeline.py       # RAG pipeline (translate→search→LLM→translate)
│   ├── vector_store.py       # ChromaDB wrapper
│   ├── scraper.py            # BeautifulSoup web scraper + seed data
│   ├── translation.py        # langdetect + deep-translator
│   ├── logger_store.py       # query logs & feedback (JSON)
│   ├── config.py             # pydantic-settings config
│   ├── models.py             # Pydantic request/response models
│   ├── seed_kb.py            # CLI script to seed KB from built-in data
│   ├── requirements.txt
│   ├── .env.example
│   └── data/
│       ├── chroma_db/        # persistent vector store (auto-created)
│       └── logs/             # query + feedback JSON logs (auto-created)
│
└── frontend/
    ├── index.html
    ├── vite.config.js
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── package.json
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css
        ├── hooks/
        │   ├── useChat.js    # conversation state + API calls
        │   └── useSpeech.js  # Web Speech API (STT + TTS)
        ├── utils/
        │   ├── api.js        # Axios client for backend
        │   ├── languages.js  # language metadata
        │   └── uuid.js
        ├── components/
        │   ├── Header.jsx
        │   ├── ChatBubble.jsx
        │   ├── TypingIndicator.jsx
        │   ├── VoiceButton.jsx
        │   ├── FeedbackBar.jsx
        │   ├── SourceCard.jsx
        │   ├── SuggestedQuestions.jsx
        │   └── LanguagePicker.jsx
        └── pages/
            ├── ChatPage.jsx   # main chat interface
            └── AdminPage.jsx  # admin panel
```

---

## ⚙️ Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Python | 3.10+ | https://python.org |
| Node.js | 18+ | https://nodejs.org |
| npm | 9+ | bundled with Node |
| Anthropic API key | — | https://console.anthropic.com |

---

## 🚀 Quick Start (Step by Step)

### Step 1 — Clone / extract the project

```bash
cd ~/projects   # or wherever you keep code
# The project folder is already nist-helpdesk/
```

### Step 2 — Set up the backend

```bash
# From the project root:
chmod +x setup_backend.sh
./setup_backend.sh
```

This creates a `.venv`, installs all Python packages, and copies `.env.example` → `.env`.

### Step 3 — Add your Anthropic API key

```bash
nano backend/.env          # or open in VS Code / any text editor
```

Set:
```
ANTHROPIC_API_KEY=sk-ant-...your-key-here...
```

You can also change the admin key:
```
ADMIN_SECRET_KEY=my_secure_password
```

### Step 4 — Seed the knowledge base (offline, no scraping needed)

```bash
cd backend
source .venv/bin/activate
python seed_kb.py
cd ..
```

This populates ChromaDB with built-in NIST University data (admissions, courses, fees,
placements, hostel, contact, etc.) — no internet required.

> **Tip:** To also scrape live data from the NIST website, start the backend first
> and use the Admin Panel → "Scrape & Index" button.

### Step 5 — Start the backend server

```bash
cd backend
source .venv/bin/activate
python main.py
```

You should see:
```
INFO  – ✅ Vector store ready – N chunks indexed
INFO  – Uvicorn running on http://0.0.0.0:8000
```

Leave this terminal open.

### Step 6 — Set up and start the frontend

In a **new terminal**:

```bash
chmod +x setup_frontend.sh
./setup_frontend.sh

cd frontend
npm run dev
```

You should see:
```
  ➜  Local:   http://localhost:5173/
```

### Step 7 — Open the app

Open **http://localhost:5173** in your browser.

---

## 🗺️ API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/health` | Health check |
| `POST` | `/api/chat` | Main chatbot endpoint |
| `POST` | `/api/feedback` | Submit feedback rating |
| `POST` | `/api/admin/scrape` | Trigger web scrape + index |
| `DELETE`| `/api/admin/kb` | Clear knowledge base |
| `GET`  | `/api/admin/kb` | List indexed documents |
| `GET`  | `/api/admin/stats` | Usage statistics |
| `GET`  | `/api/admin/queries` | Query logs |
| `GET`  | `/api/admin/feedback` | Feedback list |

All `/api/admin/*` endpoints require the header `x-admin-key: <your_key>`.

### Chat API Example

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the B.Tech courses available at NIST?",
    "session_id": "test-001",
    "response_in_original_language": true
  }'
```

---

## 🌐 Multilingual Example Queries

| Language | Query |
|----------|-------|
| English  | What is the fee structure for B.Tech? |
| Hindi    | NIST में प्रवेश के लिए क्या योग्यता चाहिए? |
| Telugu   | NIST లో ప్లేస్‌మెంట్ ఎలా ఉంటుంది? |
| Kannada  | NIST ನಲ್ಲಿ ಹಾಸ್ಟೆಲ್ ಸೌಲಭ್ಯಗಳು ಏನು? |
| Odia     | NIST ରେ କ'ଣ ପ୍ରୋଗ୍ରାମ ଅଛି? |

---

## 🔊 Voice Input

1. Click the microphone button in the chat bar.
2. Speak your query.
3. The transcript appears in the input field.
4. Click Send (or press Enter).
5. The answer can be read aloud by clicking the **Listen** button below any AI response.

> Voice input uses the browser's built-in Web Speech API (Chrome/Edge recommended).

---

## 🛠️ Admin Panel

Navigate to **http://localhost:5173/admin**

Default admin key: `change_me` (set in `backend/.env`)

Features:
- **Overview** – stats (total docs, queries, feedback, avg rating, languages used)
- **Scrape & Index** – fetch live data from nist.edu and index into ChromaDB
- **Force Refresh** – clear KB then re-index
- **Knowledge Base** tab – browse all indexed document chunks
- **Query Logs** tab – view all user queries with detected language

---

## 🧪 Testing

### Backend health
```bash
curl http://localhost:8000/api/health
```

### Test chat in English
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Tell me about NIST placements"}'
```

### Test in Hindi
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "NIST में admission कैसे लें?"}'
```

### Admin – scrape with seed data
```bash
curl -X POST http://localhost:8000/api/admin/scrape \
  -H "Content-Type: application/json" \
  -H "x-admin-key: change_me" \
  -d '{"secret_key": "change_me", "force_refresh": false}'
```

---

## 🔧 Common Issues & Fixes

| Problem | Fix |
|---------|-----|
| `ANTHROPIC_API_KEY not set` | Edit `backend/.env`, restart backend |
| `No documents indexed` | Run `python seed_kb.py` or use Admin → Scrape |
| Voice input not working | Use Chrome or Edge (Web Speech API) |
| Frontend can't reach backend | Ensure backend is on port 8000; check CORS settings |
| `pip install` fails | Upgrade pip: `pip install --upgrade pip` |
| `sentence-transformers` slow | First run downloads ~90MB model; subsequent starts are fast |

---

## 📦 Tech Stack Summary

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Tailwind CSS, Framer Motion |
| Backend | FastAPI, Python 3.10+, Uvicorn |
| LLM | Anthropic Claude (claude-sonnet-4) |
| Embeddings | `sentence-transformers` all-MiniLM-L6-v2 (local) |
| Vector DB | ChromaDB (persistent, local) |
| Scraping | BeautifulSoup4, Requests |
| Lang Detection | langdetect |
| Translation | deep-translator (Google Translate, free) |
| Voice (STT/TTS) | Web Speech API (browser-native) |

---

*Built for NIST University – Berhampur, Odisha, India*
