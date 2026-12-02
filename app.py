import streamlit as st
import pandas as pd
from transformers import pipeline

# ── Model ──────────────────────────────────────────────────────────────────────

@st.cache_resource
def load_model():
    return pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english",
    )

try:
    classifier = load_model()
except Exception as e:
    st.error(f"Failed to load model: {e}")
    classifier = None

# ── Session state ──────────────────────────────────────────────────────────────

if "history" not in st.session_state:
    st.session_state.history = []  # list of dicts: {text, label, score}

# ── Sidebar ────────────────────────────────────────────────────────────────────

EXAMPLES = [
    "I absolutely loved this movie — it was fantastic!",
    "The service was terrible and the food was cold.",
    "It was an okay experience, nothing special.",
]

with st.sidebar:
    st.header("Example sentences")
    st.write("Click one to load it into the text area.")
    for example in EXAMPLES:
        if st.button(example, use_container_width=True):
            st.session_state.input_text = example

# ── Main UI ────────────────────────────────────────────────────────────────────

st.title("Sentiment Analysis")
st.write("Paste any text below and click **Analyze** to see whether it carries a positive or negative sentiment.")

text_input = st.text_area(
    "Text to analyze",
    value=st.session_state.get("input_text", ""),
    height=140,
    placeholder="Type or paste text here…",
    key="text_area",
)

analyze_clicked = st.button("Analyze", type="primary")

if analyze_clicked:
    raw = text_input.strip()
    if not raw:
        st.warning("Please enter some text before clicking Analyze.")
    else:
        try:
            with st.spinner("Analyzing…"):
                result = classifier(raw)[0]
        except Exception as e:
            st.error(f"Analysis failed: {e}")
            result = None

        if result is not None:
            label: str = result["label"]          # "POSITIVE" or "NEGATIVE"
            score: float = result["score"]

            # Result card
            color = "#2e7d32" if label == "POSITIVE" else "#c62828"
            st.markdown(
                f"""
                <div style="
                    background-color:{color}18;
                    border-left: 5px solid {color};
                    padding: 1rem 1.25rem;
                    border-radius: 6px;
                    margin-bottom: 0.5rem;
                ">
                    <span style="font-size:1.6rem; font-weight:700; color:{color};">
                        {label}
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.write(f"**Confidence:** {score:.1%}")
            st.progress(score)

            # Save to history
            st.session_state.history.append(
                {"Text": raw, "Label": label, "Confidence": f"{score:.1%}"}
            )
            # Clear the sidebar pre-fill so the text area stays editable
            st.session_state.pop("input_text", None)

# ── History table ──────────────────────────────────────────────────────────────

if st.session_state.history:
    st.divider()
    col_left, col_right = st.columns([3, 1])
    col_left.subheader("History")
    if col_right.button("Clear history", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    df = pd.DataFrame(reversed(st.session_state.history))

    def _color_label(val: str) -> str:
        return "color: #2e7d32; font-weight:600" if val == "POSITIVE" else "color: #c62828; font-weight:600"

    st.dataframe(
        df.style.map(_color_label, subset=["Label"]),
        use_container_width=True,
        hide_index=True,
    )
