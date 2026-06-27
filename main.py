import os
import sys
import time

from dotenv import load_dotenv
from openai import APIError, OpenAI


QUESTION = "What is the capital of France, and why is it historically significant?"
REQUEST_TIMEOUT_SECONDS = 15
MAX_OUTPUT_TOKENS = 250
PREVIEW_WIDTH = 64

MODELS = [
    "openai/gpt-oss-20b:free",
    "google/gemma-4-31b-it:free",
    "cohere/north-mini-code:free",
    "nvidia/nemotron-3-super-120b-a12b:free",
]

PRICES = {model: {"input": 0.0, "output": 0.0} for model in MODELS}


def ask_model(client, question, model):
    """Call one OpenRouter model and return answer, latency, token usage, and cost."""
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": question}],
        max_tokens=MAX_OUTPUT_TOKENS,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    latency = time.perf_counter() - start

    usage = response.usage
    input_tokens = getattr(usage, "prompt_tokens", 0) or 0
    output_tokens = getattr(usage, "completion_tokens", 0) or 0
    answer = response.choices[0].message.content or ""

    prices = PRICES[model]
    cost = (
        input_tokens * prices["input"]
        + output_tokens * prices["output"]
    )

    return answer.strip(), latency, input_tokens, output_tokens, cost


def create_client():
    # Load OPENROUTER_API_KEY from .env.
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("Missing OPENROUTER_API_KEY in .env")

    # OpenRouter exposes an OpenAI-compatible API.
    return OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
    )


def ask(question, model):
    """Call one model using the question typed by the user."""
    client = create_client()
    return ask_model(client, question, model)


def make_preview(text, width=PREVIEW_WIDTH):
    preview = " ".join(text.split())
    if len(preview) <= width:
        return preview
    return preview[: width - 3] + "..."


def print_comparison_table(results):
    headers = ("Model", "Answer preview", "Latency", "Cost")
    widths = (38, PREVIEW_WIDTH, 9, 10)
    row_format = (
        f"{{:<{widths[0]}}}  "
        f"{{:<{widths[1]}}}  "
        f"{{:>{widths[2]}}}  "
        f"{{:>{widths[3]}}}"
    )

    print(row_format.format(*headers))
    print(row_format.format("-" * widths[0], "-" * widths[1], "-" * widths[2], "-" * widths[3]))

    for result in results:
        if result["error"]:
            preview = make_preview(f"ERROR: {result['error']}")
            latency = "-"
            cost = "-"
        else:
            preview = make_preview(result["answer"])
            latency = f"{result['latency']:.2f}s"
            cost = f"${result['cost']:.6f}"

        print(row_format.format(result["model"], preview, latency, cost))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    client = create_client()

    results = []

    for model in MODELS:
        try:
            answer, latency, in_tok, out_tok, cost = ask_model(client, QUESTION, model)
            results.append(
                {
                    "model": model,
                    "answer": answer,
                    "latency": latency,
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "cost": cost,
                    "error": None,
                }
            )
        except APIError as exc:
            results.append({"model": model, "error": exc})
        except Exception as exc:
            results.append({"model": model, "error": exc})

    print(f"Question: {QUESTION}\n")
    print_comparison_table(results)


if __name__ == "__main__":
    main()
