# Dyson Customer Feedback Analysis Pipeline

A production-grade data engineering workflow to analyze customer feedback for Dyson hair-care products. This project scrapes real reviews from Trustpilot, processes them using NLP (Sentiment Analysis), and visualizes actionable insights via an interactive Streamlit dashboard.

## 🚀 Features

-   **Real-Time Ingestion**: Scrapes live reviews from Trustpilot.
-   **Medallion Architecture**: Organizes data into Bronze (Raw), Silver (Cleaned), and Gold (Aggregated) layers using DuckDB.
-   **NLP Powered**: Automated sentiment analysis and keyword extraction.
-   **Interactive Dashboard**: Streamlit app with a "Data Analyst" storytelling flow (What, Why, When, Actions).
-   **Data Quality**: Pydantic-based schema validation and quality checks.

## 🛠️ Tech Stack

-   **Language**: Python 3.10+
-   **Database**: DuckDB (Serverless OLAP)
-   **Visualization**: Streamlit, Plotly
-   **NLP**: TextBlob
-   **Scraping**: BeautifulSoup4, Requests
-   **Validation**: Pydantic

## 📦 Installation

1.  **Activate the virtual environment**:
    ```powershell
    .\.dyson_env\Scripts\activate
    ```
2.  **Install dependencies** (if needed):
    ```powershell
    pip install -r requirements.txt
    ```

## ▶️ Usage

### 1. Ingest Data
Scrape reviews from Trustpilot and load them into the Bronze layer.
```powershell
python -m ingestion.loader
```

### 2. Process Data
Clean text, run sentiment analysis, and populate Silver/Gold layers.
```powershell
python -m processing.pipeline
```

### 3. Launch Dashboard
Start the Streamlit application to view insights.
```powershell
streamlit run app.py
```

## 🏗️ Project Structure

```text
core-constellation/
├── app.py                 # Streamlit Dashboard entry point
├── config.py              # Configuration settings
├── db_manager.py          # DuckDB connection and schema management
├── requirements.txt       # Project dependencies
├── ingestion/             # Data Ingestion Layer
│   ├── base.py            # Abstract DataSource class
│   ├── loader.py          # Ingestion orchestrator
│   └── trustpilot_source.py # Trustpilot scraper
├── processing/            # Transformation & NLP Layer
│   ├── cleaning.py        # Text cleaning utilities
│   ├── nlp.py             # Sentiment analysis logic
│   └── pipeline.py        # Processing orchestrator
├── quality/               # Data Quality Layer
│   ├── contracts.py       # Pydantic data models
│   └── validator.py       # Validation logic
├── ui/                    # Dashboard Components
│   └── components.py      # Reusable UI widgets
└── utils/                 # Utilities
    └── logger.py          # Logging configuration
```