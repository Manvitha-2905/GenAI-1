# ✨ Multi-Model Comparator

Ask one question, send it to four LLMs through a single [OpenRouter](https://openrouter.ai) key, and compare their answers, speed, and cost — all side by side in a clean web UI.

---

## What it does

| Feature | Detail |
|---|---|
| **4 models, 1 key** | All calls go through OpenRouter's unified endpoint |
| **Speed tracking** | Wall-clock latency per model, in seconds |
| **Cost tracking** | Token-level cost estimate per call |
| **Error isolation** | One model failing never stops the others |
| **Two interfaces** | Terminal (`main.py`) + web UI (`app.py`) |

---

## Project structure

```
multimodel-app/
├── .env              ← your OpenRouter API key (never commit this)
├── .gitignore        ← keeps .env and caches out of git
├── llm.py            ← shared engine: ask(), MODELS, PRICES
├── main.py           ← terminal entry point
├── app.py            ← Streamlit web UI
├── requirements.txt  ← dependencies
├── spec.md           ← full project specification
└── README.md         ← this file
```

---

## Quick start

### 1 — Clone and set up a virtual environment

```bash
git clone https://github.com/Manvitha-2905/GenAI-1-Multi-Model.git
cd GenAI-1-Multi-Model
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 2 — Install dependencies

```bash
pip install -r requirements.txt
```

### 3 — Add your API key

Create a `.env` file in the project root:

```
OPENROUTER_API_KEY=sk-or-...your-key-here...
```

Get a free key at [openrouter.ai/keys](https://openrouter.ai/keys). Never commit this file — it is already in `.gitignore`.

### 4 — Run (pick one)

**Terminal mode**
```bash
python main.py
```

**Web UI**
```bash
streamlit run app.py
```
Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Models used (free tier)

| Model ID | Provider |
|---|---|
| `openai/gpt-oss-20b:free` | OpenAI |
| `google/gemma-4-31b-it:free` | Google |
| `cohere/north-mini-code:free` | Cohere |
| `nvidia/nemotron-3-super-120b-a12b:free` | NVIDIA |

All four are free-tier endpoints on OpenRouter. Swap any of them by editing `MODELS` in `llm.py`.

---

## How it works

```
User question
      │
      ▼
  llm.py  ──── ask(question, model) ──────► OpenRouter API
      │                                          │
      │         (for each model)                 │
      │◄─── answer + latency + tokens + cost ────┘
      │
      ├──► main.py  →  formatted terminal table
      └──► app.py   →  Streamlit card UI
```

The key design principle: **one engine, two faces.** `llm.py` holds all model logic; both `main.py` and `app.py` simply import `ask()`.

---

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | ✅ Yes | Your OpenRouter API key |

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `401 Unauthorized` | Key not loaded | Check `.env` variable name; confirm `load_dotenv()` runs |
| `Model not found` | Wrong model ID | Copy the exact `provider/model` string from OpenRouter |
| One model hangs | Timeout | Default timeout is 30 s — adjust `REQUEST_TIMEOUT_SECONDS` in `llm.py` |
| `command not found: streamlit` | Not installed | Activate `.venv`, then `pip install -r requirements.txt` |

---

## License

MIT
