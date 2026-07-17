"""
main.py — Terminal entry point for the Multi-Model Comparison Tool.
Imports the shared engine from llm.py.
"""

import sys

from llm import MODELS, PRICES, ask, create_client
from openai import APIError

QUESTION = "What is the capital of France, and why is it historically significant?"
PREVIEW_WIDTH = 64


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _preview(text: str, width: int = PREVIEW_WIDTH) -> str:
    flat = " ".join(text.split())
    return flat if len(flat) <= width else flat[: width - 3] + "..."


def _print_table(results: list[dict]) -> None:
    col_widths = (40, PREVIEW_WIDTH, 10, 11)
    fmt = (
        f"{{:<{col_widths[0]}}} "
        f"{{:<{col_widths[1]}}} "
        f"{{:>{col_widths[2]}}} "
        f"{{:>{col_widths[3]}}}"
    )
    headers = ("Model", "Answer preview", "Latency", "Cost (USD)")
    print(fmt.format(*headers))
    print(fmt.format(*("-" * w for w in col_widths)))

    for r in results:
        if r.get("error"):
            preview  = _preview(f"ERROR: {r['error']}")
            latency  = "-"
            cost_str = "-"
        else:
            preview  = _preview(r["answer"])
            latency  = f"{r['latency']:.2f}s"
            cost_str = f"${r['cost']:.6f}"
        print(fmt.format(r["model"], preview, latency, cost_str))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    client = create_client()
    results: list[dict] = []

    for model in MODELS:
        try:
            answer, latency, in_tok, out_tok, cost = ask(QUESTION, model)
            results.append(
                {
                    "model":         model,
                    "answer":        answer,
                    "latency":       latency,
                    "input_tokens":  in_tok,
                    "output_tokens": out_tok,
                    "cost":          cost,
                    "error":         None,
                }
            )
        except APIError as exc:
            results.append({"model": model, "error": str(exc)})
        except Exception as exc:
            results.append({"model": model, "error": str(exc)})

    print(f"\nQuestion: {QUESTION}\n")
    _print_table(results)


if __name__ == "__main__":
    main()
