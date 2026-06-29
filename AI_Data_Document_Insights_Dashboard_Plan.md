# AI Data & Document Insights Dashboard

## Project Plan & Build Guide

**Author:** Pawan Rajbhar  
**Award:** WiseTech Global AI Awards — Round 2  
**Category:** Data & Intelligence  
**Submission deadline:** Friday, 14 August 2026 (6 pm AEST)  
**Repo name suggestion:** `ai-data-document-insights-dashboard`

---

## 1. Project Overview

### One-liner

> A Python + Streamlit dashboard that lets users upload CSV/Excel files for data quality and analytics insights, or upload PDF documents (contracts, quotations) for summarization, field extraction, and natural-language Q&A — with human review at the centre.

### Problem statement

Business teams spend significant time manually reviewing spreadsheets and documents for quality issues, key terms, and insights. This is slow, inconsistent, and prone to error.

### Solution

A single dashboard that:

- Validates structured data (CSV/Excel)
- Surfaces analytics insights automatically
- Extracts and summarizes unstructured documents (PDF)
- Lets users ask natural-language questions
- Generates an executive-ready summary
- Keeps human judgement in the loop for final decisions

### Why this fits "Data & Intelligence"

- Surfaces insights from raw data
- Builds dashboards and reporting views
- Enhances analytics and data trust
- Improves data access and understanding for non-technical users

---

## 2. Goals & Success Criteria

### Goals

- Build a working MVP in **2–3 weeks**
- Publish on **public GitHub** (sanitized, synthetic data only)
- Prepare a **1-page PDF** and **60-second video** for submission
- Get a **people leader endorsement** before submitting

### Success metrics (to claim in submission)

- Reduced manual data review time from ~30–45 minutes to under 5 minutes
- Automated detection of missing, duplicate, outlier, and mismatched records
- Enabled non-technical users to interact with CSV and PDF files via simple questions
- Reusable across multiple datasets and document types

---

## 3. Scope

### In scope (MVP)

- CSV/Excel upload and preview
- Data quality scoring
- Missing values, duplicates, outliers, calculation mismatches
- Auto-generated business insights
- Simple natural-language Q&A on the dataset
- PDF upload and text extraction
- Document summary
- Key field extraction (customer, value, dates, terms)
- Rule-based document Q&A
- Executive summary export (Markdown)

### Out of scope (for MVP)

- Real customer or contract data
- Production-grade LLM integration
- Multi-user authentication
- Database storage
- WiseTech internal system integration

### Stretch goals (post-MVP)

- Optional LLM integration (OpenAI / Azure OpenAI) behind a toggle
- Multi-file comparison
- Excel multi-sheet support
- DOCX support
- Export to PDF report
- Deploy to Streamlit Community Cloud for live demo

---

## 4. Privacy & Compliance Checklist

Before publishing on GitHub or submitting:

- [ ] No real customer data
- [ ] No internal pricing or contracts
- [ ] No API keys or secrets in repo
- [ ] No internal system names, architecture, or URLs
- [ ] Only synthetic / public Kaggle data
- [ ] Privacy notice visible in the app UI
- [ ] `.gitignore` includes `.env`, `*.key`, `secrets/`
- [ ] README clearly states "demo / synthetic data only"
- [ ] Aligned with WiseTech AI Guidelines

---

## 5. Tech Stack

### Core

```text
Python 3.11+
Streamlit
Pandas
NumPy
Plotly
Scikit-learn
PyPDF2 / pdfplumber
python-dotenv
```

### Optional (stretch)

```text
openai (optional, behind toggle)
langchain (optional)
faiss-cpu (optional, for vector search)
```

### Tooling

```text
Git + GitHub
VS Code
Black (formatter)
Ruff (linter)
pytest (basic tests)
```

---

## 6. Repository Structure

```text
ai-data-document-insights-dashboard/
│
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── .env.example
│
├── app.py                          # Streamlit entry point
│
├── modules/
│   ├── __init__.py
│   ├── data_loader.py              # CSV/Excel loading
│   ├── data_quality.py             # Quality scoring + checks
│   ├── data_insights.py            # Business insights from data
│   ├── data_qa.py                  # Simple NL Q&A over dataframe
│   ├── document_parser.py          # PDF text extraction
│   ├── document_extractor.py       # Key field extraction
│   ├── document_qa.py              # Rule-based PDF Q&A
│   └── summary_generator.py        # Executive summary builder
│
├── sample_data/
│   ├── retail_sales_sample.csv
│   ├── sample_quotation.pdf
│   └── sample_contract.pdf
│
├── outputs/
│   └── executive_summary.md
│
├── docs/
│   ├── architecture.md
│   ├── privacy_notice.md
│   ├── responsible_ai_usage.md
│   └── award_submission.md
│
├── screenshots/
│   ├── overview.png
│   ├── data_quality.png
│   ├── insights.png
│   └── document_qa.png
│
└── tests/
    ├── test_data_quality.py
    └── test_document_parser.py
```

---

## 7. Feature Specification

### 7.1 CSV / Excel Analyzer

| Feature | Description |
|---|---|
| Upload | User uploads `.csv` or `.xlsx` |
| Preview | First 20 rows shown |
| Shape | Rows, columns, memory size |
| Quality score | 0–100 score based on multiple checks |
| Missing values | Per-column count and percentage |
| Duplicates | Duplicate row count |
| Outliers | Detected using IQR per numeric column |
| Calculation check | e.g. `Quantity × Price = Total Amount` |
| Date validation | Invalid or future dates flagged |
| Insights | Top categories, revenue trend, AOV, age group patterns |
| Q&A | Natural-language questions answered using pandas logic |

### 7.2 PDF Document Analyzer

| Feature | Description |
|---|---|
| Upload | User uploads `.pdf` |
| Text extraction | Using PyPDF2 / pdfplumber |
| Summary | Bullet-point summary |
| Field extraction | Customer, value, dates, terms, renewal clauses |
| Risk flags | Auto-suggest review points |
| Q&A | Rule-based search across document text |

### 7.3 Executive Summary

A combined Markdown summary covering:

- Dataset quality score
- Main data risks
- Document summary
- Key fields
- Recommended human review actions

---

## 8. Data Quality Scoring Logic

Score starts at **100** and deducts based on issues:

| Check | Deduction |
|---|---|
| Missing values > 5% in a column | -5 per column (max -25) |
| Duplicate rows present | -10 |
| Outliers > 5% of rows | -10 |
| Calculation mismatches | -10 |
| Invalid dates | -5 |
| Negative values in quantity/price | -10 |
| Inconsistent category naming | -5 |

Final score is clamped between **0–100**.

Severity bands:

- 90–100: Excellent
- 75–89: Good
- 50–74: Needs review
- Below 50: High risk

---

## 9. Dataset to Use

### Recommended Kaggle dataset

**Retail Sales Dataset** — synthetic, safe, realistic.

Fields:

- Transaction ID
- Date
- Customer ID
- Gender
- Age
- Product Category
- Quantity
- Price per Unit
- Total Amount

### Sample PDFs

Create your own synthetic PDFs:

- `sample_quotation.pdf` — fake customer, fake pricing
- `sample_contract.pdf` — fake terms, fake dates

Generate these using Word → Save as PDF, or use `reportlab` in Python.

---

## 10. Build Plan (Day-by-Day)

### Week 1 — Foundation

**Day 1**

- Create GitHub repo
- Add README, LICENSE, `.gitignore`
- Set up Python virtual environment
- Install dependencies
- Commit initial structure

**Day 2**

- Build `data_loader.py`
- Build basic Streamlit `app.py` with file upload
- Show data preview

**Day 3**

- Build `data_quality.py`
- Implement missing values, duplicates, outliers checks
- Add quality score logic

**Day 4**

- Build `data_insights.py`
- Add charts: revenue by category, trend, AOV, age groups
- Use Plotly for visuals

**Day 5**

- Build `data_qa.py`
- Add 5–10 question templates
- Wire into Streamlit UI

### Week 2 — Documents & Polish

**Day 6**

- Build `document_parser.py` for PDF text extraction
- Test with synthetic quotation PDF

**Day 7**

- Build `document_extractor.py`
- Extract customer, value, dates, terms using regex

**Day 8**

- Build `document_qa.py`
- Implement rule-based search

**Day 9**

- Build `summary_generator.py`
- Generate executive Markdown summary
- Add download button in Streamlit

**Day 10**

- Add privacy notice in UI
- Polish layout, headings, colours
- Add app sidebar with navigation

### Week 3 — Submission

**Day 11**

- Take screenshots
- Update README with usage instructions
- Add architecture diagram

**Day 12**

- Write `award_submission.md` with form answers
- Draft 1-page PDF content

**Day 13**

- Record 60-second video using Clipchamp
- Export as MP4 with filename `Pawan_Rajbhar_AI_Data_Document_Dashboard.mp4`

**Day 14**

- Ask manager for endorsement (1–2 sentences)
- Final review for privacy/security
- Submit entry via the AI Awards form

---

## 11. README Template (for GitHub)

```markdown
# AI Data & Document Insights Dashboard

A Python + Streamlit dashboard that helps users analyze CSV/Excel datasets and PDF documents.
It surfaces data quality issues, business insights, document summaries, and review recommendations.

## Features

- CSV/Excel upload and data quality scoring
- Missing values, duplicates, outliers, calculation checks
- Auto-generated business insights and charts
- PDF upload, summarization, and key field extraction
- Natural-language Q&A on data and documents
- Executive summary export

## Tech Stack

Python, Streamlit, Pandas, Plotly, PyPDF2

## Getting Started

```bash
git clone https://github.com/<your-username>/ai-data-document-insights-dashboard.git
cd ai-data-document-insights-dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Privacy

This is a demo built on synthetic and public Kaggle data only.
Do not upload sensitive, customer, or confidential data.

## License

MIT
```

---

## 12. AI Awards Submission Answers (Draft)

Use these as starting points for the form.

### Title

> AI Data & Document Insights Dashboard

### Category

> Data & Intelligence

### Short description

> A Python dashboard that lets users interact with CSV/Excel data and PDF documents to surface data quality issues, generate business insights, and produce executive-ready summaries — with human review at the centre.

### Problem

> Business teams spend significant time manually reviewing spreadsheets and documents. Data quality issues, missing fields, and important contract terms are easy to miss, slowing decisions and reducing confidence in reporting.

### Solution

> I built a Python + Streamlit dashboard that automatically scores data quality, detects issues, generates analytics insights, extracts key fields from PDF documents, and produces a plain-English executive summary. Users can ask questions in natural language to explore both data and documents.

### Human judgement

> The tool does not make final decisions. It highlights risks, flags review areas, and recommends next actions. Approval, interpretation, and business decisions remain with the human reviewer.

### Impact

> - Reduced manual review time from 30–45 minutes to under 5 minutes  
> - Improved consistency in reviewing datasets and documents  
> - Enabled non-technical users to explore data using natural language  
> - Reusable across multiple datasets and document types

### Reusability

> The framework can be reused for any structured data or document type — pricing files, SKU exports, issue trackers, quotations, contracts, and process documents.

### Knowledge sharing

> Code, documentation, and usage examples are published on GitHub for internal reuse and learning.

---

## 13. 60-Second Video Script

> Business teams often work with two types of information — structured data like CSV and Excel files, and unstructured documents like PDF contracts and quotations. Reviewing both manually is slow and inconsistent.
>
> I built an AI Data & Document Insights Dashboard in Python. Users can upload a CSV file to get an automatic data quality score, detection of missing values, duplicates, and outliers, plus business insights and charts. They can also upload a PDF document to get a summary, key field extraction, and answers to natural-language questions.
>
> The tool surfaces risks and insights quickly, but keeps human review at the centre of every decision. It reduces review time from around 45 minutes to under 5 minutes and can be reused across many business datasets and document types.

---

## 14. People Leader Endorsement Template

Send this to your manager:

> Hi Shannon, I'm submitting an entry to the WiseTech AI Awards Round 2 in the Data & Intelligence category. The project is an AI Data & Document Insights Dashboard built in Python. Could you please share a 1–2 sentence endorsement confirming your support? Example:
>
> "Pawan's AI Data & Document Insights Dashboard demonstrates a practical, responsible use of AI to improve data quality review and document analysis. It is a strong example of measurable impact and reusability across business workflows."

---

## 15. Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Accidentally including internal data | Use only synthetic Kaggle data + sample PDFs |
| Scope creep | Stick to MVP; track stretch goals separately |
| Time pressure | Follow the day-by-day plan |
| PDF parsing failures | Use both PyPDF2 and pdfplumber as fallback |
| LLM cost/keys | Keep MVP rule-based; LLM is optional stretch |

---

## 16. Definition of Done

The project is "done" when:

- [ ] App runs locally with `streamlit run app.py`
- [ ] CSV upload, quality score, insights all work
- [ ] PDF upload, summary, Q&A all work
- [ ] Executive summary downloadable
- [ ] README complete with screenshots
- [ ] Repo public on GitHub, no secrets
- [ ] 1-page PDF and 60-second video ready
- [ ] Manager endorsement received
- [ ] Entry submitted via the AI Awards form

---

## 17. Next Steps (Start Here)

1. Create the GitHub repo today: `ai-data-document-insights-dashboard`
2. Set up Python virtual environment
3. Add `requirements.txt` and `app.py` skeleton
4. Download the Kaggle Retail Sales dataset
5. Build the CSV analyzer first (Days 2–5)
6. Then build the PDF analyzer (Days 6–8)
7. Polish, document, record, submit

---

**Good luck, Pawan. Build small, ship daily, keep human review at the centre.**
