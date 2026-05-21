# AI Data Analyst

A personal AI data analyst app built with Streamlit. It converts natural language questions into executable Python code and delivers insights from CSV, Excel, or JSON datasets.

## Features

- Upload CSV, Excel, or JSON datasets
- Auto-detects numeric, categorical, and datetime columns
- Generates helpful analysis prompts automatically
- Runs deterministic code for summaries, statistics, charts, and anomaly detection
- Supports custom queries with optional local LLM integration via Ollama
- Displays results as tables, text, or charts

## Requirements

- Python 3.10+
- `streamlit`
- `pandas`
- `numpy`
- `matplotlib`
- `scipy`
- `openpyxl`

Install dependencies with:

```bash
pip install -r requirements.txt
```

## Run locally

Start the app with:

```bash
streamlit run app.py
```

Then open the URL shown in the terminal.

## Usage

1. Upload a dataset file (`.csv`, `.xls`, `.xlsx`, `.json`).
2. Review the dataset preview and basic metrics.
3. Select a suggested analysis or enter a custom query.
4. Run the analysis and view results directly in the browser.

## Local LLM Support

The app can optionally use a local LLM model via `ollama` for custom prompt translation. Set `Use Local LLM` in the sidebar and provide a model name.

> Note: `ollama` is not required for the app to work. If it is unavailable, the app still executes deterministic dataset analysis.

## Project files

- `app.py` — Streamlit application UI and workflow
- `analyst.py` — data loading, prompt generation, code execution, and LLM integration
- `requirements.txt` — Python dependencies
- `styles.css` — UI styling for the Streamlit app
