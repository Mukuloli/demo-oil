## Demo Oil Assistant

A minimal Python project for an Indian Oil petrol pump assistant using LiveKit Agents, Google Realtime, Pinecone, and Firebase. This repository scaffolding prepares the project for GitHub without changing existing code.

### Features
- LiveKit Agents session with Google Realtime model and OpenAI TTS
- Firebase for petrol pump data
- Pinecone for knowledge base retrieval
- Utilities for nearest pumps and amenities search

### Project Structure
```
.
├─ KMS/
│  └─ logs/
└─ main.py
```

### Prerequisites
- Python 3.10+
- Firebase service account file `credentials.json` (keep private, not committed)
- Accounts/API keys for Google Generative AI and Pinecone

### Setup
1. Create and activate a virtual environment.
```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies.
```bash
pip install -r requirements.txt
```

3. Create a `.env` from the example and fill values.
```bash
copy .env.example .env
```

Required variables:
- `PINECONE_API_KEY`
- `GOOGLE_API_KEY`

4. Place your Firebase service account as `credentials.json` in the repository root.

### Run
```bash
python main.py dev
```

### Notes
- Do not commit `credentials.json` or real `.env` values. The `.gitignore` prevents them from being tracked.
- The code expects a Pinecone index named `petrol-pump-india-oil` and Firebase collections `petrol_pumps_123` and `routes`.

### License
MIT. See `LICENSE`.


