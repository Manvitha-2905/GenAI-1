import streamlit as st
from main import MODELS, ask

DEFAULT_QUESTION = "What is the capital of France, and why is it historically significant?"


def format_error(error):
    message = str(error)
    cause = getattr(error, "__cause__", None)
    if cause:
        message = f"{message} Cause: {cause}"
    return message


st.set_page_config(
    page_title="Multi-Model Comparison Tool",
    page_icon="🔍",
    layout="wide",
)

# Session state
if "running" not in st.session_state:
    st.session_state.running = False
if "results" not in st.session_state:
    st.session_state.results = []

st.title("Multi-Model Comparison Tool")
st.caption("Ask one question, choose OpenRouter models, and compare their responses side by side.")

question = st.text_area("Question", value=DEFAULT_QUESTION, height=140)

selected_models = st.multiselect(
    "Models",
    options=MODELS,
    default=MODELS,
    key="model_select_v2",
)

clicked = st.button("Compare models", type="primary", disabled=st.session_state.running)

if clicked:
    if not question.strip():
        st.warning("Please type a question before comparing models.")
    elif not selected_models:
        st.warning("Please select at least one model.")
    else:
        st.session_state.running = True
        st.session_state.results = []
        st.rerun()

if st.session_state.running:
    with st.spinner("Comparing models..."):
        results = []
        for model in selected_models:
            try:
                answer, latency, in_tokens, out_tokens, cost = ask(question, model)
                results.append({
                    "model": model,
                    "answer": answer,
                    "latency": latency,
                    "cost": cost,
                    "error": None,
                })
            except Exception as exc:
                results.append({
                    "model": model,
                    "answer": "",
                    "latency": None,
                    "cost": 0.0,
                    "error": format_error(exc),
                })
        st.session_state.results = results
        st.session_state.running = False
        st.rerun()

if st.session_state.results:
    columns = st.columns(4)
    for column, result in zip(columns, st.session_state.results):
        with column:
            st.header(result["model"])

            if result["error"]:
                st.error(result["error"])
                latency_display = "-"
            else:
                st.write(result["answer"])
                latency_display = f"{result['latency']:.2f}s"

            left, right = st.columns(2)
            left.metric("Latency", latency_display)
            right.metric("Cost (USD)", f"${result['cost']:.6f}")

    st.caption(
        "Prices are illustrative estimates based on published OpenRouter rates "
        "and may not reflect actual charges."
    )
