# Design Document

## Overview

The sentiment analysis app is a single-file Streamlit application (`app.py`). It loads a pre-trained DistilBERT model once per server process, provides a text input area with an "Analyze" button, shows a color-coded result card, and maintains a per-session analysis history. There is no backend service, database, or build step — the entire application runs inside a single Python process.

## Architecture

```
Browser (Streamlit frontend)
        │
        │  HTTP (Streamlit WebSocket)
        ▼
app.py  ──┬──  load_model()          @st.cache_resource
          │        └── HuggingFace pipeline (DistilBERT SST-2)
          ├──  Sidebar (example sentences)
          ├──  Main area (text input, Analyze button, result card)
          └──  History section (DataFrame, Clear button)
                    └── st.session_state.history  (list[dict])
```

The app follows a **reactive, top-to-bottom render loop**: every user interaction triggers a full Python re-execution from the top of `app.py`. Streamlit's session state and cache decorators provide the only statefulness.

## Components and Interfaces

### 1. Model Loader (`load_model`)

```python
@st.cache_resource
def load_model():
    return pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english",
    )
```

- Decorated with `@st.cache_resource` so the model is loaded exactly once per server process and reused on every subsequent render.
- Called at module level; any `Exception` raised during load is caught by the caller and shown as an `st.error`.

### 2. Session State Initialisation

```python
if "history" not in st.session_state:
    st.session_state.history = []
```

Executed on every render; the guard ensures the list is created only once per browser session.

### 3. Sidebar — Example Sentences

```python
EXAMPLES = [
    "I absolutely loved this movie — it was fantastic!",
    "The service was terrible and the food was cold.",
    "It was an okay experience, nothing special.",
]
```

One `st.button` per example. Clicking sets `st.session_state.input_text` to the example string, which is consumed as the default value of the text area on the next render.

### 4. Text Input and Analysis

| Element | Streamlit call | Notes |
|---|---|---|
| Text area | `st.text_area(value=st.session_state.get("input_text", ""))` | Pre-filled from session state when an example is loaded |
| Analyze button | `st.button("Analyze", type="primary")` | Primary-styled button |
| Spinner | `st.spinner("Analyzing…")` | Shown while classifier runs |
| Result card | `st.markdown(...)` with inline CSS | Color-coded border + heading |
| Confidence display | `st.write` + `st.progress` | Score formatted as `f"{score:.1%}"` |

**Input validation:** `text_input.strip()` is checked; an empty result triggers `st.warning` and skips classification.

**Post-analysis cleanup:** `st.session_state.pop("input_text", None)` removes the sidebar pre-fill so subsequent text-area edits are not overwritten.

### 5. History Table

- Stored as `list[dict]` in `st.session_state.history`, with keys `Text`, `Label`, `Confidence`.
- New entries are **appended**; the DataFrame is constructed with `pd.DataFrame(reversed(...))` so the most recent entry renders first.
- Label column styled via `DataFrame.style.map(_color_label, subset=["Label"])`.
- "Clear history" button sets `st.session_state.history = []` and calls `st.rerun()`.

## Data Models

### Analysis Result (dict)

```python
{
    "Text":       str,   # trimmed input text
    "Label":      str,   # "POSITIVE" or "NEGATIVE"
    "Confidence": str,   # formatted score, e.g. "92.3%"
}
```

### Session State Keys

| Key | Type | Description |
|---|---|---|
| `history` | `list[dict]` | Ordered list of Analysis Results; index 0 is oldest |
| `input_text` | `str` (optional) | Sidebar pre-fill; deleted after analysis |

### Classifier Interface

The HuggingFace `pipeline` returns:

```python
[{"label": "POSITIVE" | "NEGATIVE", "score": float}]  # score ∈ (0, 1)
```

The app always reads `result[0]["label"]` and `result[0]["score"]`.

### Color Mapping

```python
def _color_label(val: str) -> str:
    return "color: #2e7d32; font-weight:600" if val == "POSITIVE" \
           else "color: #c62828; font-weight:600"
```

| Label | Hex color | Meaning |
|---|---|---|
| `POSITIVE` | `#2e7d32` | Green |
| `NEGATIVE` | `#c62828` | Red |

The same color is used for both the result card border and the history table label column.

## Error Handling

| Scenario | Handling |
|---|---|
| Model fails to load | `st.error` with exception message; app renders but Analyze will not function |
| Empty / whitespace-only input | `st.warning("Please enter some text before clicking Analyze.")` |
| Classifier raises during analysis | Should be wrapped in `try/except`; display `st.error` with message |

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Input Trimming Before Classification

*For any* string that contains leading or trailing whitespace but is non-empty after stripping, when the user clicks "Analyze" the classifier SHALL be called with the stripped version of the string, never with the raw padded input.

**Validates: Requirements 2.4**

---

### Property 2: Confidence Score Formatting

*For any* floating-point confidence score `s` in the range [0, 1] returned by the Classifier, the string displayed to the user SHALL equal `f"{s:.1%}"` — a percentage rounded to one decimal place.

**Validates: Requirements 2.6**

---

### Property 3: Example Sentence Load

*For any* example sentence in the `EXAMPLES` list, clicking its sidebar button SHALL set `st.session_state.input_text` to exactly that sentence string, with no truncation or modification.

**Validates: Requirements 3.2**

---

### Property 4: History Ordering

*For any* existing history list of length `n` and any new Analysis Result `r`, after `r` is appended to `st.session_state.history` the DataFrame rendered to the user SHALL have `r` as its first row (index 0), and the previously displayed first row SHALL appear at index 1.

**Validates: Requirements 4.2**

---

### Property 5: Label Color Mapping

*For any* label string `v`, `_color_label(v)` SHALL return the green CSS string when `v == "POSITIVE"` and the red CSS string otherwise — consistent with the result card colors defined in the design.

**Validates: Requirements 4.3, 2.5**

---

### Property 6: Clear History Empties State

*For any* non-empty `st.session_state.history` list, after the "Clear history" action is triggered, `st.session_state.history` SHALL be an empty list.

**Validates: Requirements 4.5**


## Testing Strategy

**Unit / example tests** cover discrete, non-variable behaviors: model loading smoke check, empty-input warning, result card color rendering, history table visibility, sidebar button count, and the post-analysis cleanup of `input_text`.

**Property-based tests** cover the six correctness properties above using a library such as Hypothesis:

| Property | Generator | What varies |
|---|---|---|
| Input trimming (P1) | Strings with random leading/trailing whitespace around a non-empty core | Whitespace amount, text content |
| Confidence formatting (P2) | `floats(min_value=0.0, max_value=1.0)` | Score value across the full range |
| Example sentence load (P3) | `sampled_from(EXAMPLES)` | Which example is selected |
| History ordering (P4) | Lists of Analysis Result dicts + one new result | History length, result content |
| Label color mapping (P5) | `sampled_from(["POSITIVE", "NEGATIVE"])` | Label value |
| Clear history (P6) | Non-empty `list[dict]` of Analysis Results | History length and content |

Each property test runs a minimum of 100 Hypothesis examples. Tests that interact with `st.session_state` use `unittest.mock` to patch session state and the HuggingFace `pipeline` call, keeping tests fast and free of network or GPU dependencies.
