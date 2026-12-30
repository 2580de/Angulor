# Z1 Hybrid Learning Chatbot

Z1 is a small web chatbot that checks its SQLite knowledge base first and optionally calls Gemini when no sufficiently similar saved question is found. If Gemini is not configured or unavailable, Z1 remains usable in local-memory mode.

## Requirements
- Python 3.10 or newer
- Internet only for installing packages and optional Gemini requests

## Run locally
From the repository root:

```bash
cd z1
python -m venv .venv
```

Activate the environment:
- Linux/macOS/Termux: `source .venv/bin/activate`
- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`

Install and start:

```bash
pip install -r requirements.txt
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

Open http://127.0.0.1:8000 in a browser.

## Optional Gemini setup
Set GEMINI_API_KEY in the server environment. The default model is `gemini-3.5-flash-lite`; confirm current model availability and free-tier quota in Google AI Studio before relying on it. Never put the key in frontend JavaScript or commit a real key.

Linux/macOS/Termux:
```bash
export GEMINI_API_KEY="YOUR_KEY_HERE"
```

Then restart Uvicorn. Without a key, local memory still works.

## Tests
From inside `z1/`:

```bash
python -m unittest discover -s tests -v
```

## API
- GET `/api/health`
- POST `/api/chat` with JSON `{"message":"What is a neuron?"}`
- POST `/api/learn` with JSON `{"question":"...","answer":"..."}`
- GET `/api/history`
- GET `/api/knowledge`

## Learning behaviour
Use the Teach Z1 form to store an answer. Z1 then retrieves it for exact or sufficiently similar questions. It does not automatically trust every chat message as training data.

## Deployment
The included `render.yaml` is a Render blueprint. Select the repository and deploy the blueprint. Add GEMINI_API_KEY as a secret environment variable if desired. For persistent SQLite data on Render, attach a persistent disk and set Z1_DB_PATH to a path on that disk; without a persistent disk, local database data may be lost when the service restarts or redeploys.

## Security and limitations
This is an educational starter, not a production multi-user service. The initial version has no user accounts, rate limiting, moderation, or private per-user memory. Do not store secrets or sensitive personal data in the knowledge base.
