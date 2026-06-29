# AI Data & Document Insights Dashboard

[![Python Version](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Streamlit App](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A unified **Python + Streamlit** dashboard designed to automate structured data quality audits, plot key business intelligence metrics, and parse unstructured PDF documents (such as quotations and contract service agreements). 

It highlights calculation errors, outliers, duplicate records, extracts metadata, flags commercial risks (e.g. automatic renewals), and offers a natural-language search agent (offline rule-based or LLM-enabled via Gemini/OpenAI).

---

## 🌟 Key Features

1. **📊 Structured Data Quality Auditor**
   - Automatically calculates a composite **Data Quality Score (0–100)**.
   - Audits missing values, duplicate records, and numeric outliers (via IQR).
   - Validates mathematical calculations (e.g., checks if `Quantity * Price == Total Amount` across all rows).
   - Identifies date range inconsistencies (future dates) and category casing/whitespace variations.

2. **📈 Business Intelligence Analytics**
   - Renders interactive **Plotly** visualizations based on auto-detected schemas.
   - Plots daily sales revenue trends, product category shares, customer age brackets, and transaction splits.

3. **📄 PDF Contract & Quotation parser**
   - Extracts key contract metadata: Customer name, document valuation, effective/expiry dates, payment terms, and governing law.
   - Audits commercial compliance risk items (e.g. flags auto-renewal clauses, cancellation notice timelines, or late payment penalty interest).
   - Visualizes page-by-page raw text extractors.

4. **💬 Dual-Mode Natural Language Q&A**
   - **Offline Mode**: A keyword overlapping search parser that queries both the spreadsheet records and PDF text blocks entirely offline.
   - **LLM Mode (Optional)**: If you provide your own API key, it uses **Google Gemini** (`gemini-2.5-flash`) or **OpenAI** (`gpt-4o-mini`) to write Pandas expressions, execute queries, and cite contract passages.

5. **📝 Executive Summary Builder**
   - Compiles audits and document extractions into an executive-ready report.
   - Provides recommendations for human review.
   - Exportable / downloadable directly as a Markdown (`.md`) file.

---

## 📂 Repository Structure

```text
ai-data-document-insights-dashboard/
│
├── .gitignore                      # Configured exclusions (venv, secrets, cache)
├── .env.example                    # Template for API credentials
├── LICENSE                         # MIT License
├── README.md                       # Documentation & Build Guide
├── pyproject.toml                  # Project metadata
├── requirements.txt                # Unified dependency list
│
├── app.py                          # Streamlit entry point & dashboard layout
├── main.py                         # Root execution shell (launches Streamlit)
├── generate_samples.py              # Script to generate synthetic test CSVs & PDFs
│
├── modules/                        # Analytical libraries
│   ├── __init__.py
│   ├── data_loader.py              # Loads spreadsheets & infers column types
│   ├── data_quality.py             # Score evaluator and quality checks
│   ├── data_insights.py            # Business KPI and Plotly chart engines
│   ├── data_qa.py                  # Regex data Q&A and LLM Pandas coder
│   ├── document_parser.py          # Multipage text PDF reader
│   ├── document_extractor.py       # Heuristic metadata & risk classifier
│   ├── document_qa.py              # Local TF-IDF keyword search & LLM document context QA
│   └── summary_generator.py        # Markdown report generator
│
├── sample_data/                    # Seeding folder for synthetic data
│   ├── retail_sales_sample.csv     # CSV with intentional duplicates, outliers, and math errors
│   ├── sample_quotation.pdf        # Mock client price quotation PDF
│   └── sample_contract.pdf         # Mock legal service contract agreement PDF
│
└── tests/                          # Automated Pytest suite
    ├── test_data_quality.py
    └── test_document_parser.py
```

---

## 🚀 Quick Start (Setup & Run)

Follow these simple steps to download and run the dashboard locally.

### Prerequisites
- Python 3.11 or newer installed on your computer.

---

### Step 1: Clone the Repository
```bash
git clone https://github.com/<your-username>/ai-data-document-insights-dashboard.git
cd ai-data-document-insights-dashboard
```

### Step 2: Set up Virtual Environment & Install Dependencies

You can use the standard python `venv` tool or the fast modern `uv` installer.

#### Option A: Using `pip` (Standard)
```bash
# Create the virtual environment
python -m venv .venv

# Activate it (Windows)
.venv\Scripts\activate
# Activate it (macOS/Linux)
source .venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

#### Option B: Using `uv` (Recommended / 10x Faster)
```bash
# Sync and install the packages
uv pip install -r requirements.txt
```

---

### Step 3: Run the Application

You can launch the dashboard using the root executable script:
```bash
# Windows / macOS / Linux
.venv\Scripts\python.exe main.py
```
*(Alternatively, you can run `streamlit run app.py` directly).*

The terminal will print the URL to access the dashboard. Open your browser to:
👉 **[http://localhost:8501](http://localhost:8501)**

---

## 🧪 Testing the Dashboard

1. **Auto-Generated Mock Data**: When you run the dashboard, if the `sample_data/` files do not exist, they are auto-generated. You can load them instantly in the dashboard sidebar or landing page cards by clicking **"Load Sales CSV"** or **"Load Contract PDF"**.
2. **Reviewing Results**:
   - Check the **Data Analytics** tab to verify that quality errors (e.g., calculation errors, duplicates) in `retail_sales_sample.csv` are successfully flagged.
   - Check the **Document Analysis** tab to inspect the extracted terms from the sample quotation and contract PDFs.
3. **Running the Test Suite**:
   To execute the automated unit tests, run:
   ```bash
   .venv\Scripts\python.exe -m pytest tests/
   ```

---

## 🔒 Privacy, Security & Compliance

- **Synthetic Data**: This application works entirely with generated synthetic sales numbers and fake quotation agreements. **Never** upload real customer data, internal pricing, or production database files.
- **In-Memory Keys**: If you choose to enable the optional LLM Q&A toggle, API keys are entered directly in the Streamlit UI. They are held in-memory for the duration of the web session, never saved, and never logged.
- **Environment Variables**: You can optionally configure API keys via a local `.env` file by copying `.env.example` to `.env` and entering your keys. The `.env` file is excluded from git track by default.
