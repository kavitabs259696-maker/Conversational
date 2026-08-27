# Flow AI — Flask + Gemini Chat Application

A modular Flask application with a served browser frontend, Google Gemini responses, conversation memory, SQLite history, and NLP preprocessing.

---

## Project Structure

```
flow-ai/
│
├── app.py              Entry point / app factory
├── config.py           Environment-based configuration
├── extensions.py       Shared Flask extensions
├── frontend/           Served browser client
├── requirements.txt    Python dependencies
├── .env                YOUR secrets (never commit this)
├── .env.example        Template for .env
├── .gitignore
│
├── database/
│   └── flow_ai.db      SQLite database (auto-created)
│
├── models/
│   ├── chat.py         Chat session model
│   └── message.py      Message model
│
├── routes/
│   └── chat_routes.py  REST API endpoints
│
├── services/
│   ├── gemini_service.py   Gemini API calls + title generation
│   ├── nlp_service.py      NLP preprocessing
│   └── chat_service.py     Business logic / orchestration
│
├── utils/
│   └── helpers.py      Utility functions
│
└── tests/
    └── test_api.py     API and integration tests (Gemini mocked)
```

---

## Setup (Windows)

### 1 — Prerequisites
- Python 3.11 or newer: https://www.python.org/downloads/
- A Gemini API key: https://aistudio.google.com/app/apikey

### 2 — Create a virtual environment

Open a terminal in the `flow-ai` folder:

```cmd
cd "d:\kavita bs\flow-ai"
python -m venv venv
venv\Scripts\activate
```

### 3 — Install dependencies

```cmd
pip install -r requirements.txt
```

### 4 — Create your `.env` file

Copy the example and fill in your keys:

```cmd
copy .env.example .env
```

Open `.env` and set:

```
GEMINI_API_KEY=AIza...your_actual_key_here...
GEMINI_MODEL=gemini-3.6-flash
SECRET_KEY=any-long-random-string
DATABASE_URL=sqlite:///database/flow_ai.db
FLASK_ENV=development
PORT=5000
```

> ⚠️ **Never commit `.env` to Git.** It is already listed in `.gitignore`.

### 5 — Run the backend

```cmd
python app.py
```

You should see:

```
INFO  Starting Flow AI backend on http://127.0.0.1:5000
INFO  Database tables created/verified.
```

### 6 — Open the application

Open `http://127.0.0.1:5000/` after starting Flask. The backend serves the frontend and API from the same origin.

---

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/health` | Health check |
| POST | `/api/chats` | Create new chat |
| GET | `/api/chats` | List all chats |
| GET | `/api/chats/<id>` | Load conversation |
| PUT | `/api/chats/<id>` | Rename chat |
| DELETE | `/api/chats/<id>` | Delete chat |
| POST | `/api/chats/<id>/messages` | Send message → Gemini |

---

## Running Tests

Tests use an in-memory SQLite database and mock Gemini so no credits are consumed:

```cmd
pip install pytest
python -m pytest tests/ -v
```

---

## Common Errors

| Error | Solution |
|-------|----------|
| `GEMINI_API_KEY is not set` | Add your key to `.env` |
| `ModuleNotFoundError: google.genai` | Run `pip install google-genai` |
| `Address already in use` | Another process is on port 5000 — change `PORT=5001` in `.env` |
| `CORS error in browser` | Make sure Flask is running before opening the frontend |
| `503 Unable to generate response` | Check your Gemini API key and internet connection |

---

## Production Notes

- Set `FLASK_ENV=production` in `.env`
- Use a production WSGI server: `pip install gunicorn` then `gunicorn app:create_app()`
- Set `FRONTEND_ORIGINS` to a comma-separated list of allowed frontend origins
- Use a proper `SECRET_KEY` (random 32+ chars)
- Consider PostgreSQL instead of SQLite for multi-user load
