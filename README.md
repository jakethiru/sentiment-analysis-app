cd D:\sentiment-analysis-app
@'
# Sentiment Analysis App

A Streamlit app that classifies text as positive or negative using a Hugging Face transformer model. It shows the label, a confidence score, and a history of your analyses.

## Features

- Analyze any text and see the label and confidence
- Color-coded results (green for positive, red for negative)
- History table of past analyses, with a Clear history button
- Example sentences in the sidebar
- Error handling for model loading and inference failures

## Setup

Requires Python 3.10 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Run

```bash
python -m streamlit run app.py
```

Then open http://localhost:8501. The first run downloads the model, so it may take a minute.

## Tests

```bash
python -m pytest tests/ -v
```

## License

See [LICENSE](LICENSE).
'@ |
