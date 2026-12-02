# Requirements Document

## Introduction

A web-based sentiment analysis application built with Streamlit and a pre-trained DistilBERT model. Users submit free-form text and receive an immediate positive or negative classification with a confidence score. The app maintains a session history of all analyses and provides example sentences to help users get started quickly.

## Glossary

- **App**: The Streamlit web application that hosts the sentiment analysis interface.
- **Classifier**: The Hugging Face `distilbert-base-uncased-finetuned-sst-2-english` pipeline used to classify sentiment.
- **Analysis Result**: The output of the Classifier for a single input, consisting of a label (POSITIVE or NEGATIVE) and a confidence score between 0 and 1.
- **History**: The ordered list of Analysis Results accumulated during a user session, stored in Streamlit session state.
- **Example Sentence**: A pre-defined text string displayed in the sidebar that a user can load into the input area with a single click.
- **Confidence Score**: A floating-point value between 0 and 1 representing the Classifier's certainty in its label.

## Requirements

### Requirement 1: Model Loading

**User Story:** As a user, I want the sentiment model to load automatically when the app starts, so that I can analyze text without any setup steps.

#### Acceptance Criteria

1. WHEN the App starts, THE Classifier SHALL be loaded using Streamlit's `@st.cache_resource` decorator so that the model is loaded only once per server process.
2. IF the Classifier fails to load, THEN THE App SHALL display an error message describing the failure.

---

### Requirement 2: Text Input and Analysis

**User Story:** As a user, I want to enter text and trigger a sentiment analysis, so that I can determine whether the text carries a positive or negative sentiment.

#### Acceptance Criteria

1. THE App SHALL provide a multi-line text area for users to enter or paste text.
2. THE App SHALL provide an "Analyze" button that initiates sentiment classification of the text area contents.
3. WHEN the "Analyze" button is clicked and the text area is empty, THE App SHALL display a warning message prompting the user to enter text.
4. WHEN the "Analyze" button is clicked and the text area contains text, THE App SHALL pass the trimmed input to the Classifier and display the Analysis Result.
5. WHEN the Classifier returns an Analysis Result, THE App SHALL display the label (POSITIVE or NEGATIVE) in a color-coded card — green for POSITIVE and red for NEGATIVE.
6. WHEN the Classifier returns an Analysis Result, THE App SHALL display the Confidence Score as a percentage rounded to one decimal place alongside a progress bar reflecting the same value.

---

### Requirement 3: Example Sentences

**User Story:** As a user, I want to load pre-defined example sentences into the input area, so that I can quickly explore the app without typing.

#### Acceptance Criteria

1. THE App SHALL display at least three Example Sentences in the sidebar.
2. WHEN a user clicks an Example Sentence button, THE App SHALL populate the text area with the corresponding Example Sentence text.

---

### Requirement 4: Session History

**User Story:** As a user, I want to see a history of all analyses I have performed during my session, so that I can compare results across multiple inputs.

#### Acceptance Criteria

1. WHILE at least one Analysis Result exists in the session, THE App SHALL display a history table showing each prior input text, its label, and its Confidence Score.
2. WHEN a new Analysis Result is produced, THE App SHALL append the result to the History so that the most recent entry appears first in the history table.
3. THE App SHALL apply color-coded styling to the Label column in the history table — green for POSITIVE and red for NEGATIVE — matching the result card styling.
4. THE App SHALL provide a "Clear history" button that removes all entries from the History.
5. WHEN the "Clear history" button is clicked, THE App SHALL remove all entries from the History and re-render the page so the history table is no longer visible.

---

### Requirement 5: Session State Persistence

**User Story:** As a user, I want my history to persist across interactions within the same session, so that I do not lose prior results when I submit new text.

#### Acceptance Criteria

1. THE App SHALL store the History in Streamlit session state so that it persists across page interactions within the same browser session.
2. WHEN a user loads an Example Sentence and then clicks "Analyze", THE App SHALL clear the sidebar pre-fill from session state after the analysis so that subsequent edits to the text area are not overwritten.
