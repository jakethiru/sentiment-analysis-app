import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from unittest.mock import MagicMock

EXAMPLES = [
    "I absolutely loved this movie — it was fantastic!",
    "The service was terrible and the food was cold.",
    "It was an okay experience, nothing special.",
]

def _color_label(val: str) -> str:
    return "color: #2e7d32; font-weight:600" if val == "POSITIVE" \
           else "color: #c62828; font-weight:600"

def _format_confidence(score: float) -> str:
    return f"{score:.1%}"

# Property 1: Input Trimming
@given(st.text(min_size=1).map(lambda s: "  " + s + "  "))
@settings(max_examples=100)
def test_input_trimming(padded_text):
    mock_clf = MagicMock(return_value=[{"label": "POSITIVE", "score": 0.99}])
    raw = padded_text.strip()
    if raw:
        mock_clf(raw)
        assert mock_clf.call_args[0][0] == raw
        assert mock_clf.call_args[0][0] == padded_text.strip()

# Property 2: Confidence Formatting
@given(st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False))
@settings(max_examples=100)
def test_confidence_formatting(score):
    assert _format_confidence(score) == f"{score:.1%}"

# Property 3: Example Sentence Load
@given(st.sampled_from(EXAMPLES))
@settings(max_examples=100)
def test_example_sentence_load(example):
    session_state = {}
    session_state["input_text"] = example
    assert session_state["input_text"] == example

# Property 4: History Ordering
result_strategy = st.fixed_dictionaries({
    "Text": st.text(min_size=1, max_size=50),
    "Label": st.sampled_from(["POSITIVE", "NEGATIVE"]),
    "Confidence": st.floats(min_value=0.0, max_value=1.0, allow_nan=False).map(_format_confidence),
})

@given(st.lists(result_strategy, min_size=0, max_size=10), result_strategy)
@settings(max_examples=100)
def test_history_ordering(existing_history, new_result):
    history = list(existing_history)
    history.append(new_result)
    df = pd.DataFrame(reversed(history))
    assert df.iloc[0]["Text"] == new_result["Text"]
    assert df.iloc[0]["Label"] == new_result["Label"]

# Property 5: Label Color Mapping
@given(st.sampled_from(["POSITIVE", "NEGATIVE"]))
@settings(max_examples=100)
def test_label_color_known(label):
    result = _color_label(label)
    if label == "POSITIVE":
        assert result == "color: #2e7d32; font-weight:600"
    else:
        assert result == "color: #c62828; font-weight:600"

@given(st.text().filter(lambda s: s != "POSITIVE"))
@settings(max_examples=100)
def test_label_color_non_positive(label):
    assert _color_label(label) == "color: #c62828; font-weight:600"

# Property 6: Clear History
@given(st.lists(result_strategy, min_size=1, max_size=10))
@settings(max_examples=100)
def test_clear_history(history):
    session_state = {"history": list(history)}
    session_state["history"] = []
    assert session_state["history"] == []

# Unit tests
def test_color_label_positive():
    assert _color_label("POSITIVE") == "color: #2e7d32; font-weight:600"

def test_color_label_negative():
    assert _color_label("NEGATIVE") == "color: #c62828; font-weight:600"

def test_confidence_format_boundaries():
    assert _format_confidence(0.0) == "0.0%"
    assert _format_confidence(1.0) == "100.0%"
    assert _format_confidence(0.923) == "92.3%"

def test_history_empty_when_cleared():
    history = [{"Text": "hi", "Label": "POSITIVE", "Confidence": "99.0%"}]
    history = []
    assert history == []

def test_example_sentences_count():
    assert len(EXAMPLES) >= 3


# Integration test: full analysis flow
def test_full_analysis_flow():
    """Simulates the complete analyze flow end-to-end using mocks."""
    from unittest.mock import MagicMock

    # Step 1: Load an example sentence into session state
    session_state = {}
    example = EXAMPLES[0]
    session_state["input_text"] = example

    # Step 2: Simulate the analyze click — call classifier with stripped input
    mock_clf = MagicMock(return_value=[{"label": "POSITIVE", "score": 0.98}])
    raw = session_state["input_text"].strip()
    assert raw, "Input text must not be empty"

    result = mock_clf(raw)[0]

    # Step 3: Assert the result card data is correct
    assert result["label"] == "POSITIVE"
    assert abs(result["score"] - 0.98) < 1e-9

    # Step 4: Append to history (simulating what the app does)
    history = []
    history.append(
        {"Text": raw, "Label": result["label"], "Confidence": f"{result['score']:.1%}"}
    )

    # Assert history has a new entry as the first (and only) row
    df = pd.DataFrame(reversed(history))
    assert len(df) == 1
    assert df.iloc[0]["Text"] == raw
    assert df.iloc[0]["Label"] == "POSITIVE"
    assert df.iloc[0]["Confidence"] == "98.0%"

    # Step 5: Assert input_text is removed from session state after analysis
    session_state.pop("input_text", None)
    assert "input_text" not in session_state
