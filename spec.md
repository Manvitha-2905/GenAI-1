# Spec — Multi-Model Comparison Tool

## Goal

Ask one question to four LLMs via a single OpenRouter API key and show each answer with its
speed and cost, so the right model for a given task can be chosen with data instead of guesswork.

---

## Inputs

- A single question (string). Hardcoded in `main.py`; editable text area in `app.py`.

## Output (per model)

| Field | Description |
|---|---|
| `answer` | The model's reply text |
| `latency` | Wall-clock time for the call, in seconds |
| `in_tokens` | Prompt token count (from `response.usage`) |
| `out_tokens` | Completion token count |
| `cost` | Estimated USD: `in_tokens × price_in + out_tokens × price_out` |

---

## Models (OpenRouter IDs)

```
openai/gpt-oss-20b:free
google/gemma-4-31b-it:free
cohere/north-mini-code:free
nvidia/nemotron-3-super-120b-a12b:free
```

All are free-tier endpoints. Prices default to `$0.00` per token; update `PRICES` in `llm.py`
with live rates from [openrouter.ai/models](https://openrouter.ai/models) if needed.

---

## Architecture

```
llm.py          ← shared engine (ask, MODELS, PRICES, create_client)
main.py         ← terminal interface — imports llm.py
app.py          ← Streamlit web interface — imports llm.py
.env            ← secrets only (OPENROUTER_API_KEY)
requirements.txt← pinned dependencies
```

**One engine, two faces.** `llm.py` is the single source of truth for model logic.
Neither `main.py` nor `app.py` duplicates any model-calling code.

---

## Pipeline

1. Load `OPENROUTER_API_KEY` from `.env` via `python-dotenv`.
2. Create an OpenAI-compatible client pointed at `https://openrouter.ai/api/v1`.
3. For each model:
   a. Record `start = time.perf_counter()`.
   b. Send `messages=[{"role": "user", "content": question}]`.
   c. Record `latency = time.perf_counter() - start`.
   d. Read `response.usage` for token counts.
   e. Compute cost from `PRICES`.
4. Return `(answer, latency, in_tokens, out_tokens, cost)`.
5. Render results — terminal table or Streamlit card columns.

---

## Functional requirements

| ID | Requirement | Status |
|---|---|---|
| FR-1 | Accept a question (hardcoded + editable in UI) | ✅ |
| FR-2 | Load API key from `.env` — never in source code | ✅ |
| FR-3 | Send question to four models via OpenRouter | ✅ |
| FR-4 | Measure each call's latency in seconds | ✅ |
| FR-5 | Read token usage and compute cost per call | ✅ |
| FR-6 | Handle each model's errors independently | ✅ |
| FR-7 | Present four results side by side | ✅ |

---

## Error handling

Every model call in `ask()` is wrapped in `try/except`. In `main.py`, errors are caught per-loop
iteration so remaining models still run. In `app.py`, a failed model renders its error message in
its card column while the others display normally.

---

## Security

- API key lives only in `.env`.
- `.gitignore` ensures `.env` is never tracked by git.
- No secrets appear in source code, logs, or UI output.

---

## Definition of done

- [ ] Running `python main.py` shows four answers, each with speed and cost.
- [ ] Running `streamlit run app.py` opens a browser UI with four model cards.
- [ ] Disabling one model (e.g. wrong name) does not stop the others.
- [ ] No API key appears anywhere in the source code or git history.

---

## Out of scope (this version)

- Streaming responses
- Chat history / multi-turn conversations
- User accounts or deployment
- Database persistence

---

## Stretch goals (post-done)

- Sort results by cost or latency.
- Add a fifth model or read the model list from a config file.
- Save each run to `results.csv`.
- Add a 1–5 quality rating per model answer.
