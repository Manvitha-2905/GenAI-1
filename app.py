"""
app.py — Streamlit web UI for the Multi-Model Comparison Tool.
Blue → pink Canva-inspired gradient theme.
"""

import streamlit as st
from llm import MODELS, ask

# ── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Model Comparator",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Background */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 45%, #24243e 100%);
    min-height: 100vh;
}

/* Hide Streamlit default top bar and footer */
header[data-testid="stHeader"] { display: none !important; }
#MainMenu { display: none !important; }
footer { display: none !important; }
.block-container { padding-top: 2.5rem !important; }

/* Hero */
.hero-title {
    text-align: center;
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #a78bfa, #ec4899, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.25rem;
    line-height: 1.2;
}
.hero-sub {
    text-align: center;
    font-size: 1.05rem;
    color: #c4b5fd;
    margin-bottom: 2rem;
}

/* Labels */
label, .stTextArea label, .stMultiSelect label {
    color: #c4b5fd !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
}

/* Textarea — visible white text */
textarea {
    background: rgba(255,255,255,0.1) !important;
    border: 1.5px solid rgba(167,139,250,0.45) !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-size: 1rem !important;
    caret-color: #f472b6 !important;
}
textarea:focus {
    border-color: #ec4899 !important;
    box-shadow: 0 0 0 3px rgba(236,72,153,0.2) !important;
}
textarea::placeholder {
    color: rgba(255,255,255,0.3) !important;
    -webkit-text-fill-color: rgba(255,255,255,0.3) !important;
}

/* Multiselect */
.stMultiSelect > div > div {
    background: rgba(255,255,255,0.08) !important;
    border: 1.5px solid rgba(167,139,250,0.4) !important;
    border-radius: 12px !important;
}
.stMultiSelect span[data-baseweb="tag"] {
    background: linear-gradient(90deg, #7c3aed, #db2777) !important;
    border-radius: 8px !important;
}

/* Compare button */
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #7c3aed 0%, #db2777 100%) !important;
    border: none !important;
    border-radius: 50px !important;
    color: white !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 0.65rem 2rem !important;
    box-shadow: 0 4px 20px rgba(219,39,119,0.4) !important;
    transition: transform 0.15s, box-shadow 0.15s !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(219,39,119,0.6) !important;
}

/* Result cards */
.result-card {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(167,139,250,0.25);
    border-radius: 16px;
    padding: 1.4rem 1.5rem 1.6rem;
    backdrop-filter: blur(10px);
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.result-card:hover {
    border-color: rgba(236,72,153,0.5);
}
.model-provider {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    background: linear-gradient(90deg, #a78bfa, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.2rem;
}
.model-name {
    font-size: 0.9rem;
    font-weight: 600;
    color: #e9d5ff;
    margin-bottom: 0.9rem;
    word-break: break-all;
}
.card-divider {
    border: none;
    border-top: 1px solid rgba(167,139,250,0.2);
    margin: 0.8rem 0 1rem;
}
.answer-text {
    font-size: 0.96rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.75;
    white-space: pre-wrap;
    word-break: break-word;
}
.error-box {
    font-size: 0.88rem;
    color: #fca5a5;
    background: rgba(239,68,68,0.12);
    border: 1px solid rgba(239,68,68,0.3);
    border-radius: 10px;
    padding: 0.8rem 1rem;
}
.metrics-row {
    display: flex;
    gap: 0.75rem;
    margin-top: 1.2rem;
}
.metric-pill {
    flex: 1;
    background: rgba(124,58,237,0.2);
    border: 1px solid rgba(167,139,250,0.25);
    border-radius: 10px;
    padding: 0.5rem 0.6rem;
    text-align: center;
}
.metric-lbl {
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: #c4b5fd;
    margin-bottom: 0.15rem;
}
.metric-val {
    font-size: 1rem;
    font-weight: 700;
    color: #f3f0ff;
}

/* Warning */
.stAlert {
    border-radius: 12px !important;
    background: rgba(245,158,11,0.12) !important;
    border: 1px solid rgba(245,158,11,0.3) !important;
    color: #fde68a !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(167,139,250,0.4); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ── Session state ──────────────────────────────────────────────────────────
if "running"  not in st.session_state: st.session_state.running  = False
if "results"  not in st.session_state: st.session_state.results  = []
if "question" not in st.session_state: st.session_state.question = ""

# ── Hero ───────────────────────────────────────────────────────────────────
st.markdown('<h1 class="hero-title">✨ Multi-Model Comparator</h1>', unsafe_allow_html=True)
st.markdown('<p class="hero-sub">Ask one question · Compare four AI models · See speed &amp; cost side by side</p>', unsafe_allow_html=True)

# ── Inputs ─────────────────────────────────────────────────────────────────
DEFAULT_Q = "What is the capital of France, and why is it historically significant?"

question = st.text_area(
    "Your question",
    value=DEFAULT_Q,
    height=110,
    placeholder="Type your question here…",
    disabled=st.session_state.running,
)

selected_models = st.multiselect(
    "Models to compare",
    options=MODELS,
    default=MODELS,
    disabled=st.session_state.running,
)

col_btn, col_tip = st.columns([1, 4])
with col_btn:
    compare_clicked = st.button(
        "🚀  Compare Models",
        type="primary",
        disabled=st.session_state.running,
        use_container_width=True,
    )
with col_tip:
    st.markdown(
        "<small style='color:#9d8ec2;line-height:3;'>"
        "Free-tier OpenRouter endpoints · API key loaded from <code style='color:#c4b5fd'>.env</code>"
        "</small>",
        unsafe_allow_html=True,
    )

# ── Validation ─────────────────────────────────────────────────────────────
if compare_clicked:
    if not question.strip():
        st.warning("⚠️  Please type a question before comparing.")
    elif not selected_models:
        st.warning("⚠️  Please select at least one model.")
    else:
        st.session_state.running  = True
        st.session_state.results  = []
        st.session_state.question = question
        st.rerun()

# ── Run model calls ────────────────────────────────────────────────────────
if st.session_state.running:
    with st.spinner("🔄  Querying models — hang tight…"):
        raw = []
        for model in selected_models:
            try:
                answer, latency, in_tok, out_tok, cost = ask(st.session_state.question, model)
                raw.append({"model": model, "answer": answer, "latency": latency, "cost": cost, "error": None})
            except Exception as exc:
                raw.append({"model": model, "answer": "", "latency": None, "cost": 0.0, "error": str(exc)})
    st.session_state.results = raw
    st.session_state.running = False
    st.rerun()

# ── Results ────────────────────────────────────────────────────────────────
if st.session_state.results:
    st.markdown("<hr style='border:none;border-top:1px solid rgba(167,139,250,0.2);margin:1.5rem 0 1rem'/>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:#c4b5fd;font-size:0.88rem;margin-bottom:1.2rem;'>"
        f"📋 Results for: <em style='color:#f3f0ff;font-style:italic;'>{st.session_state.question}</em></p>",
        unsafe_allow_html=True,
    )

    cols = st.columns(len(st.session_state.results))
    for col, r in zip(cols, st.session_state.results):
        with col:
            provider   = r["model"].split("/")[0].capitalize()
            model_short = r["model"].split("/")[-1]

            if r["error"]:
                body = f'<div class="error-box">⚠️ {r["error"]}</div>'
                lat  = "–"
                cost = "–"
            else:
                safe = (r["answer"]
                        .replace("&", "&amp;")
                        .replace("<", "&lt;")
                        .replace(">", "&gt;"))
                body = f'<div class="answer-text">{safe}</div>'
                lat  = f"{r['latency']:.2f} s"
                cost = f"${r['cost']:.6f}"

            st.markdown(f"""
<div class="result-card">
  <div class="model-provider">{provider}</div>
  <div class="model-name">{model_short}</div>
  <hr class="card-divider"/>
  {body}
  <div class="metrics-row">
    <div class="metric-pill">
      <div class="metric-lbl">⚡ Latency</div>
      <div class="metric-val">{lat}</div>
    </div>
    <div class="metric-pill">
      <div class="metric-lbl">💰 Cost</div>
      <div class="metric-val">{cost}</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

    st.markdown(
        "<p style='text-align:center;color:#6b7280;font-size:0.75rem;margin-top:1.5rem;'>"
        "Prices are illustrative estimates and may not reflect actual OpenRouter charges.</p>",
        unsafe_allow_html=True,
    )
