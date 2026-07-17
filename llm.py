"""
llm.py — Core engine for the Multi-Model Comparison Tool.
Shared by main.py (terminal) and app.py (web UI).
"""

import os
import time

from dotenv import load_dotenv
from openai import OpenAI, APIError

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

REQUEST_TIMEOUT_SECONDS = 30
MAX_OUTPUT_TOKENS = 300

MODELS = [
    "openai/gpt-oss-20b:free",
    "google/gemma-4-31b-it:free",
    "cohere/north-mini-code:free",
    "nvidia/nemotron-3-super-120b-a12b:free",
]

# All free-tier models → $0 per token (update with live rates if needed)
PRICES = {model: {"input": 0.0, "output": 0.0} for model in MODELS}

# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------

def create_client() -> OpenAI:
    """Load API key from .env and return an OpenAI-compatible OpenRouter client."""
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENROUTER_API_KEY not found. "
            "Add it to a .env file in the project root."
        )
    return OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
    )

# ---------------------------------------------------------------------------
# Core ask function
# ---------------------------------------------------------------------------

def ask(question: str, model: str) -> tuple[str, float, int, int, float]:
    """
    Send *question* to *model* via OpenRouter.

    Returns
    -------
    answer      : str   — the model's reply
    latency     : float — wall-clock seconds for the call
    in_tokens   : int   — prompt token count
    out_tokens  : int   — completion token count
    cost        : float — estimated USD cost
    """
    client = create_client()

    start = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": question}],
        max_tokens=MAX_OUTPUT_TOKENS,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    latency = time.perf_counter() - start

    usage = response.usage
    in_tokens  = getattr(usage, "prompt_tokens",     0) or 0
    out_tokens = getattr(usage, "completion_tokens", 0) or 0
    answer     = (response.choices[0].message.content or "").strip()

    prices = PRICES.get(model, {"input": 0.0, "output": 0.0})
    cost   = in_tokens * prices["input"] + out_tokens * prices["output"]

    return answer, latency, in_tokens, out_tokens, cost
