# Implementation Plan: Sentiment Analysis App

## Overview

Enhance and validate the existing `app.py` Streamlit application by filling implementation gaps (error handling, input trimming), adding tests that cover all correctness properties, and wiring everything together so the app behaves exactly as specified.

## Tasks

- [x] 1. Add error handling for model loading and classifier execution
  - Wrap the `load_model()` call at module level in a `try/except`; display `st.error` with the exception message if loading fails
  - Wrap the `classifier(raw)` call inside `analyze_clicked` in a `try/except`; display `st.error` with the exception message if inference fails
  - _Requirements: 1.2, 2.4_

- [x] 2. Verify and enforce input trimming before classification
  - [x] 2.1 Confirm that `text_input.strip()` result is passed to the classifier (not the raw `text_input`)
    - Inspect the existing code path; if the stripped value is not already passed, update the call
    - _Requirements: 2.4_
  - [-]* 2.2 Write property test for input trimming (Property 1)
    - Use Hypothesis `text()` strategy with added leading/trailing whitespace
    - Assert the classifier mock is called with the stripped string, never the padded one
    - **Property 1: Input Trimming Before Classification**
    - **Validates: Requirements 2.4**

- [ ] 3. Write property test for confidence score formatting (Property 2)
  - [ ]* 3.1 Write property test for confidence score formatting
    - Use Hypothesis `floats(min_value=0.0, max_value=1.0)`
    - Assert displayed string equals `f"{score:.1%}"` for every generated score
    - **Property 2: Confidence Score Formatting**
    - **Validates: Requirements 2.6**

- [ ] 4. Write property test for example sentence loading (Property 3)
  - [ ]* 4.1 Write property test for example sentence load
    - Use Hypothesis `sampled_from(EXAMPLES)` strategy
    - Simulate a sidebar button click and assert `st.session_state.input_text` equals the selected example exactly
    - **Property 3: Example Sentence Load**
    - **Validates: Requirements 3.2**

- [ ] 5. Write property test for history ordering (Property 4)
  - [ ]* 5.1 Write property test for history ordering
    - Use Hypothesis lists of Analysis Result dicts plus one new result
    - Assert new result appears as first row in the reversed DataFrame
    - **Property 4: History Ordering**
    - **Validates: Requirements 4.2**

- [ ] 6. Write property test for label color mapping (Property 5)
  - [ ]* 6.1 Write property test for label color mapping
    - Use Hypothesis `sampled_from(["POSITIVE", "NEGATIVE"])` strategy
    - Assert `_color_label("POSITIVE")` returns the green CSS string and any other value returns the red CSS string
    - **Property 5: Label Color Mapping**
    - **Validates: Requirements 4.3, 2.5**

- [ ] 7. Write property test for clear history (Property 6)
  - [ ]* 7.1 Write property test for clear history
    - Use Hypothesis non-empty lists of Analysis Result dicts
    - Assert `st.session_state.history` is an empty list after the clear action
    - **Property 6: Clear History Empties State**
    - **Validates: Requirements 4.5**

- [ ] 8. Write unit tests for discrete behaviors
  - [ ]* 8.1 Write unit tests for model loading smoke check and empty-input warning
    - Test that `load_model()` returns a callable without raising
    - Test that clicking Analyze with empty text triggers `st.warning` and skips classifier
    - _Requirements: 1.1, 2.3_
  - [ ]* 8.2 Write unit tests for result card, history table, and sidebar
    - Test that POSITIVE renders green card and NEGATIVE renders red card
    - Test that history table is hidden when `st.session_state.history` is empty and visible when non-empty
    - Test that sidebar renders exactly `len(EXAMPLES)` buttons
    - Test that `st.session_state.pop("input_text", None)` is called after analysis
    - _Requirements: 2.5, 3.1, 4.1, 5.2_

- [x] 9. Checkpoint — Ensure all tests pass
  - Run `pytest` and confirm all property and unit tests pass; ask the user if any failures arise.

- [x] 10. Wire up and final integration check
  - [x] 10.1 Confirm session state persistence across interactions
    - Verify `st.session_state.history` accumulates results across multiple analyses in the same session without resetting
    - _Requirements: 5.1_
  - [x] 10.2 Confirm post-analysis cleanup of `input_text`
    - Verify that after an example is loaded and Analyze is clicked, `input_text` key is removed from session state
    - _Requirements: 5.2_
  - [ ]* 10.3 Write integration test for full analysis flow
    - Simulate: load example → click Analyze → check result card, history entry, and `input_text` removal
    - _Requirements: 2.4, 2.5, 2.6, 4.2, 5.2_

- [x] 11. Final checkpoint — Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests use Hypothesis with a minimum of 100 examples each; session state and the HuggingFace `pipeline` are patched with `unittest.mock`
- Unit tests are complementary to property tests — both are needed for full coverage

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1"] },
    { "id": 1, "tasks": ["2.1"] },
    { "id": 2, "tasks": ["2.2", "3.1", "4.1", "5.1", "6.1", "7.1"] },
    { "id": 3, "tasks": ["8.1", "8.2"] },
    { "id": 4, "tasks": ["9"] },
    { "id": 5, "tasks": ["10.1", "10.2"] },
    { "id": 6, "tasks": ["10.3"] },
    { "id": 7, "tasks": ["11"] }
  ]
}
```
