import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime

# Import modules
from modules.data_loader import load_data_file, infer_column_types
from modules.data_quality import check_data_quality
from modules.data_insights import get_summary_metrics, generate_charts
from modules.data_qa import query_offline, query_llm
from modules.document_parser import extract_text_from_pdf
from modules.document_extractor import extract_key_fields
from modules.document_qa import search_document_offline, search_document_llm
from modules.summary_generator import generate_executive_report

# Page Config
st.set_page_config(
    page_title="AI Data & Document Insights Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling via markdown CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.2rem;
    }
    
    .sub-header {
        font-size: 1.1rem;
        font-weight: 400;
        color: #475569;
        margin-bottom: 2rem;
    }
    
    .card-container {
        display: flex;
        flex-wrap: wrap;
        gap: 1.2rem;
        margin-bottom: 1.5rem;
    }
    
    .kpi-card {
        flex: 1 1 200px;
        background: #FFFFFF;
        padding: 1.25rem;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
    }
    
    .kpi-title {
        font-size: 0.85rem;
        font-weight: 500;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }
    
    .kpi-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0F172A;
    }
    
    .quality-badge {
        display: inline-block;
        padding: 0.4rem 0.8rem;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.85rem;
        text-align: center;
        margin-top: 0.5rem;
    }
    
    .badge-Excellent {
        background-color: #DCFCE7;
        color: #15803D;
        border: 1px solid #BBF7D0;
    }
    
    .badge-Good {
        background-color: #DBEAFE;
        color: #1D4ED8;
        border: 1px solid #BFDBFE;
    }
    
    .badge-Review {
        background-color: #FEF3C7;
        color: #B45309;
        border: 1px solid #FDE68A;
    }
    
    .badge-Risk {
        background-color: #FEE2E2;
        color: #B91C1C;
        border: 1px solid #FCA5A5;
    }
    
    .sidebar-desc {
        font-size: 0.85rem;
        color: #64748B;
        line-height: 1.4;
        margin-bottom: 1.5rem;
    }
    
    .risk-card {
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 0.8rem;
        border-left: 4px solid;
    }
    
    .risk-Warning {
        background-color: #FFFBEB;
        border-color: #D97706;
        color: #78350F;
    }
    
    .risk-Info {
        background-color: #EFF6FF;
        border-color: #2563EB;
        color: #1E3A8A;
    }
    
    .risk-header {
        font-weight: 600;
        font-size: 0.95rem;
        margin-bottom: 0.25rem;
    }
    
    .risk-body {
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE SETUP -----------------
if "df" not in st.session_state:
    st.session_state.df = None
if "df_name" not in st.session_state:
    st.session_state.df_name = None
if "doc_results" not in st.session_state:
    st.session_state.doc_results = None
if "doc_name" not in st.session_state:
    st.session_state.doc_name = None
if "doc_text" not in st.session_state:
    st.session_state.doc_text = None
if "doc_pages" not in st.session_state:
    st.session_state.doc_pages = None
if "data_quality_results" not in st.session_state:
    st.session_state.data_quality_results = None
if "data_metrics" not in st.session_state:
    st.session_state.data_metrics = None

# Ensure sample files exist
base_dir = os.path.dirname(os.path.abspath(__file__))
sample_dir = os.path.join(base_dir, "sample_data")
csv_path = os.path.join(sample_dir, "retail_sales_sample.csv")
quote_path = os.path.join(sample_dir, "sample_quotation.pdf")
contract_path = os.path.join(sample_dir, "sample_contract.pdf")

if not (os.path.exists(csv_path) and os.path.exists(quote_path) and os.path.exists(contract_path)):
    try:
        from generate_samples import main as generate_main
        generate_main()
    except Exception as e:
        st.warning(f"Unable to auto-generate sample files: {str(e)}")

# Helper to load sample files
def load_sample_csv():
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        st.session_state.df = df
        st.session_state.df_name = "retail_sales_sample.csv"
        # Run analysis
        st.session_state.data_quality_results = check_data_quality(df)
        st.session_state.data_metrics = get_summary_metrics(df)
        st.success("Sample Retail Sales CSV loaded successfully!")

def load_sample_pdf(filepath, filename):
    if os.path.exists(filepath):
        with open(filepath, "rb") as f:
            parsed = extract_text_from_pdf(f)
            if parsed["success"]:
                st.session_state.doc_text = parsed["full_text"]
                st.session_state.doc_pages = parsed["pages"]
                st.session_state.doc_name = filename
                st.session_state.doc_results = extract_key_fields(parsed["full_text"])
                st.success(f"Sample PDF '{filename}' loaded and analyzed!")
            else:
                st.error(f"Error parsing PDF: {parsed.get('error')}")

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.markdown('<div class="main-header" style="font-size: 1.5rem; text-align: center;">⚡ Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-desc" style="text-align: center;">AI Data & Document Insights</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Section: Upload Data
    st.subheader("📁 Upload Files")
    
    uploaded_data = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
    if uploaded_data:
        try:
            df = load_data_file(uploaded_data, uploaded_data.name)
            st.session_state.df = df
            st.session_state.df_name = uploaded_data.name
            st.session_state.data_quality_results = check_data_quality(df)
            st.session_state.data_metrics = get_summary_metrics(df)
            st.toast("Structured dataset uploaded and analyzed!")
        except Exception as e:
            st.error(f"Error loading file: {str(e)}")
            
    uploaded_doc = st.file_uploader("Upload PDF Document", type=["pdf"])
    if uploaded_doc:
        parsed = extract_text_from_pdf(uploaded_doc)
        if parsed["success"]:
            st.session_state.doc_text = parsed["full_text"]
            st.session_state.doc_pages = parsed["pages"]
            st.session_state.doc_name = uploaded_doc.name
            st.session_state.doc_results = extract_key_fields(parsed["full_text"])
            st.toast("PDF document uploaded and analyzed!")
        else:
            st.error(f"Error parsing PDF: {parsed.get('error')}")
            
    # Section: Load Samples
    st.subheader("💡 Sample Data")
    col_csv, col_pdf1 = st.columns(2)
    with col_csv:
        if st.button("Load Sales CSV", key="btn_sample_csv", use_container_width=True):
            load_sample_csv()
    with col_pdf1:
        if st.button("Load Quotation PDF", key="btn_sample_quote", use_container_width=True):
            load_sample_pdf(quote_path, "sample_quotation.pdf")
            
    if st.button("Load Contract PDF", key="btn_sample_contract", use_container_width=True):
        load_sample_pdf(contract_path, "sample_contract.pdf")
        
    st.markdown("---")
    
    # Section: AI Configuration
    st.subheader("🤖 LLM Settings")
    llm_enabled = st.toggle("Enable LLM Integration", value=False, help="Toggle between offline rule-based processing and cloud-based LLM agents.")
    
    provider = "Google Gemini"
    api_key = ""
    if llm_enabled:
        provider = st.selectbox("Select Provider", ["Google Gemini", "OpenAI"])
        api_key = st.text_input("Enter API Key", type="password", help=f"Your API key will only be used to process requests in this local session.")
        if provider == "Google Gemini":
            st.caption("Gemini model: `gemini-2.5-flash`")
        else:
            st.caption("OpenAI model: `gpt-4o-mini`")
            
    st.markdown("---")
    
    # Privacy Notice
    st.subheader("🔒 Privacy & Compliance")
    st.markdown(
        "<div class='sidebar-desc'>"
        "<b>Demo Mode Only:</b> This application runs on synthetic/public data. "
        "Do not upload proprietary corporate data or credentials. "
        "API keys are stored securely in-memory and never logged."
        "</div>",
        unsafe_allow_html=True
    )

# ----------------- MAIN PANEL -----------------
# App Title Layout
st.markdown('<div class="main-header">AI Data & Document Insights Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">A unified portal for structured data auditing, Plotly business analytics, and key term extraction from PDF records.</div>', unsafe_allow_html=True)

# 1. Landing view when no files are loaded
if st.session_state.df is None and st.session_state.doc_results is None:
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Welcome to the Insights Dashboard")
        st.markdown(
            "This application bridges the gap between structured databases and unstructured contracts/quotes. "
            "It gives you a 360-degree compliance review, analytics charts, and a natural language search agent."
        )
        
        st.markdown("#### Features:")
        st.markdown("- **📊 Data Quality Check:** Automatic calculation audit, outlier tagging, duplicate identification, and numerical scoring.")
        st.markdown("- **📈 Business Intelligence:** Dynamic, interactive Plotly visualizations outlining transactions, timelines, and demographics.")
        st.markdown("- **📄 Contract Intelligence:** Parse legal entities, financial totals, execution timelines, and flag hidden compliance risks (like auto-renewals).")
        st.markdown("- **💬 Hybrid Q&A:** Ask questions about your dataset or contract, answered immediately by our rule engine or powered by Gemini/OpenAI.")
        st.markdown("- **📝 Executive Summaries:** Export unified summaries as standard Markdown reports for immediate stakeholder sharing.")
        
    with col2:
        st.info("💡 **Ready to test?** Click one of the quick-start buttons below to load synthetic test data instantly.")
        st.subheader("Load Synthetic CSV & PDFs:")
        
        c1, c2 = st.columns(2)
        with c1:
            if st.button("📊 Load Sample Sales Dataset", key="main_load_csv", use_container_width=True):
                load_sample_csv()
        with c2:
            if st.button("📄 Load Sample Quotation PDF", key="main_load_quote", use_container_width=True):
                load_sample_pdf(quote_path, "sample_quotation.pdf")
                
        if st.button("📜 Load Sample Contract PDF", key="main_load_contract", use_container_width=True):
            load_sample_pdf(contract_path, "sample_contract.pdf")
            
        st.image("https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=800&q=80", caption="Modular Data Analytics Portal", use_container_width=True)

else:
    # 2. Main tabs view when data is loaded
    tab_data, tab_doc, tab_qa, tab_summary = st.tabs([
        "📊 Data Analytics",
        "📄 Document Analysis",
        "💬 Interactive Q&A",
        "📝 Executive Summary"
    ])
    
    # ----------------- TAB: DATA ANALYTICS -----------------
    with tab_data:
        if st.session_state.df is not None:
            df = st.session_state.df
            dq = st.session_state.data_quality_results
            metrics = st.session_state.data_metrics
            
            st.markdown(f"### Dataset Analytics: `{st.session_state.df_name}`")
            
            # KPI Container Cards
            st.markdown('<div class="card-container">', unsafe_allow_html=True)
            col_kpi1, col_kpi2, col_kpi3, col_kpi4, col_kpi5 = st.columns(5)
            
            with col_kpi1:
                rating = dq["rating"]
                st.markdown(
                    f'<div class="kpi-card">'
                    f'<div class="kpi-title">Data Quality Score</div>'
                    f'<div class="kpi-value">{dq["score"]}/100</div>'
                    f'<span class="quality-badge badge-{rating}">{rating}</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            with col_kpi2:
                rev_val = f"${metrics['total_revenue']:,.2f}" if metrics['total_revenue'] is not None else "N/A"
                st.markdown(
                    f'<div class="kpi-card">'
                    f'<div class="kpi-title">Total Revenue</div>'
                    f'<div class="kpi-value">{rev_val}</div>'
                    f'<span style="font-size:0.8rem; color:#64748B;">Sums positive column totals</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            with col_kpi3:
                st.markdown(
                    f'<div class="kpi-card">'
                    f'<div class="kpi-title">Record Volume</div>'
                    f'<div class="kpi-value">{metrics["total_records"]:,}</div>'
                    f'<span style="font-size:0.8rem; color:#64748B;">Total spreadsheet rows</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            with col_kpi4:
                aov_val = f"${metrics['aov']:,.2f}" if metrics['aov'] is not None else "N/A"
                st.markdown(
                    f'<div class="kpi-card">'
                    f'<div class="kpi-title">Average Order Value</div>'
                    f'<div class="kpi-value">{aov_val}</div>'
                    f'<span style="font-size:0.8rem; color:#64748B;">Mean purchase ticket size</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            with col_kpi5:
                st.markdown(
                    f'<div class="kpi-card">'
                    f'<div class="kpi-title">Top Category</div>'
                    f'<div class="kpi-value" style="font-size: 1.15rem; line-height: 1.3; font-weight: 600;">{metrics["top_category"]}</div>'
                    f'<span style="font-size:0.8rem; color:#64748B;">Highest segment share</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Quality Checks expander details
            st.subheader("🔍 Quality Audit Details")
            col_checks_left, col_checks_right = st.columns(2)
            
            with col_checks_left:
                for check in dq["checks"][:4]:
                    status_icon = "✅" if check["status"] == "Pass" else "⚠️"
                    color_class = "normal" if check["status"] == "Pass" else "warning"
                    with st.expander(f"{status_icon} **{check['name']}** (Deducted {check['deduction']} pts)"):
                        st.markdown(f"**Details:** {check['details']}")
                        if check["items"]:
                            st.markdown("**Flagged Anomalies:**")
                            for it in check["items"][:8]: # Cap visible anomalies list
                                st.markdown(f"- {it}")
                            if len(check["items"]) > 8:
                                st.markdown(f"*- and {len(check['items'])-8} other rows...*")
                                
            with col_checks_right:
                for check in dq["checks"][4:]:
                    status_icon = "✅" if check["status"] == "Pass" else "⚠️"
                    with st.expander(f"{status_icon} **{check['name']}** (Deducted {check['deduction']} pts)"):
                        st.markdown(f"**Details:** {check['details']}")
                        if check["items"]:
                            st.markdown("**Flagged Anomalies:**")
                            for it in check["items"][:8]:
                                st.markdown(f"- {it}")
                            if len(check["items"]) > 8:
                                st.markdown(f"*- and {len(check['items'])-8} other rows...*")

            # Business Intelligence Plots
            st.subheader("📈 Interactive Analytics Charts")
            charts = generate_charts(df)
            
            if charts:
                col_c1, col_c2 = st.columns(2)
                
                # Check for trend line chart
                if "sales_trend" in charts:
                    with col_c1:
                        st.plotly_chart(charts["sales_trend"], use_container_width=True)
                
                # Check for bar chart
                if "category_revenue" in charts:
                    with col_c2:
                        st.plotly_chart(charts["category_revenue"], use_container_width=True)
                        
                col_c3, col_c4 = st.columns(2)
                if "age_distribution" in charts:
                    with col_c3:
                        st.plotly_chart(charts["age_distribution"], use_container_width=True)
                if "gender_split" in charts:
                    with col_c4:
                        st.plotly_chart(charts["gender_split"], use_container_width=True)
            else:
                st.warning("Could not auto-generate charts from the loaded dataset's schema.")
                
            # Data preview
            with st.expander("📄 Raw Dataset Preview (First 20 Rows)"):
                st.dataframe(df.head(20), use_container_width=True)
                
        else:
            st.warning("No CSV/Excel dataset has been loaded. Upload a file or click 'Load Sales CSV' in the sidebar.")
            
    # ----------------- TAB: DOCUMENT ANALYSIS -----------------
    with tab_doc:
        if st.session_state.doc_results is not None:
            doc_res = st.session_state.doc_results
            st.markdown(f"### Document Analysis: `{st.session_state.doc_name}`")
            
            col_t1, col_t2 = st.columns([3, 2])
            
            with col_t1:
                st.subheader("🔑 Extracted Terms")
                
                # Render metadata in key-value list table style
                term_data = {
                    "Metadata Key": [
                        "🏢 Client / Counterparty Name",
                        "💰 Financial Valuation / Price",
                        "📅 Commencement / Effective Date",
                        "⏳ Expiration / Renewal Date",
                        "💳 Billing / Payment Schedule",
                        "⚖️ Governing Legal Jurisdiction"
                    ],
                    "Extracted Value": [
                        doc_res.get("customer", "Not detected"),
                        doc_res.get("value", "Not detected"),
                        doc_res.get("effective_date", "Not detected"),
                        doc_res.get("expiration_date", "Not detected"),
                        doc_res.get("payment_terms", "Not detected"),
                        doc_res.get("governing_law", "Not detected")
                    ]
                }
                st.table(pd.DataFrame(term_data))
                
            with col_t2:
                st.subheader("⚠️ Legal Risks & Compliance Flags")
                risks = doc_res.get("risks", [])
                
                if risks:
                    for r in risks:
                        st.markdown(
                            f'<div class="risk-card risk-{r["risk_level"]}">'
                            f'<div class="risk-header">⚠️ {r["topic"]}</div>'
                            f'<div class="risk-body">{r["description"]}</div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                else:
                    st.success("No automatic renewals, late penalties, or cancellation notice clauses flagged.")
                    
            # Raw text previewer
            with st.expander("📝 View Raw Extracted Text Page-by-Page"):
                if st.session_state.doc_pages:
                    for p in st.session_state.doc_pages:
                        st.markdown(f"**--- PAGE {p['page_number']} ---**")
                        st.text(p["text"])
                        st.markdown("---")
        else:
            st.warning("No PDF document has been analyzed. Upload a document or select a sample in the sidebar.")
            
    # ----------------- TAB: INTERACTIVE Q&A -----------------
    with tab_qa:
        st.subheader("💬 Ask Your Data & Documents")
        st.markdown(
            "Type a natural language question. The system will look inside your spreadsheet dataset or "
            "uploaded PDF to extract the answer."
        )
        
        # QA Selector
        sources_to_query = []
        if st.session_state.df is not None:
            sources_to_query.append("CSV Dataset")
        if st.session_state.doc_results is not None:
            sources_to_query.append("PDF Document")
            
        if not sources_to_query:
            st.warning("Please load a CSV dataset or a PDF document to activate Q&A.")
        else:
            qa_source = st.radio("Choose Target Source for Question:", sources_to_query, horizontal=True)
            
            # Prompt suggestions
            st.markdown("<small style='color: #64748B;'>Suggested queries based on loaded samples:</small>", unsafe_allow_html=True)
            s_col1, s_col2, s_col3 = st.columns(3)
            
            clicked_suggestion = ""
            with s_col1:
                if qa_source == "CSV Dataset":
                    if st.button("What is the total revenue?", key="sug_csv_rev", use_container_width=True):
                        clicked_suggestion = "What is the total revenue?"
                else:
                    if st.button("What are the payment terms?", key="sug_pdf_pay", use_container_width=True):
                        clicked_suggestion = "What are the payment terms?"
            with s_col2:
                if qa_source == "CSV Dataset":
                    if st.button("Which product category is top?", key="sug_csv_cat", use_container_width=True):
                        clicked_suggestion = "Which product category is top?"
                else:
                    if st.button("When does this agreement expire?", key="sug_pdf_exp", use_container_width=True):
                        clicked_suggestion = "When does this agreement expire?"
            with s_col3:
                if qa_source == "CSV Dataset":
                    if st.button("Show columns with missing values", key="sug_csv_miss", use_container_width=True):
                        clicked_suggestion = "Show columns with missing values"
                else:
                    if st.button("Who are the parties involved?", key="sug_pdf_part", use_container_width=True):
                        clicked_suggestion = "Who are the parties involved?"

            # Text input
            user_question = st.text_input(
                "Ask a question:", 
                value=clicked_suggestion or "", 
                placeholder="e.g. Find the highest transaction value",
                key="qa_input"
            )
            
            if st.button("Query Agent", key="btn_run_qa", type="primary") or clicked_suggestion:
                question_to_send = user_question or clicked_suggestion
                if not question_to_send:
                    st.warning("Please enter a question.")
                else:
                    with st.spinner("Analyzing question..."):
                        if qa_source == "CSV Dataset":
                            df = st.session_state.df
                            if llm_enabled:
                                if not api_key:
                                    st.error("Please enter your API Key in the sidebar to run LLM queries.")
                                else:
                                    res = query_llm(df, question_to_send, provider, api_key)
                                    st.markdown("### Answer:")
                                    st.markdown(res["answer"])
                                    if res.get("code_run"):
                                        st.caption(f"Executed pandas expression: `{res['code_run']}`")
                                    if res.get("data") is not None:
                                        st.subheader("Result Data Table:")
                                        st.dataframe(res["data"], use_container_width=True)
                            else:
                                res = query_offline(df, question_to_send)
                                st.markdown("### Answer:")
                                st.markdown(res["answer"])
                                if res.get("data") is not None:
                                    st.subheader("Calculated Result:")
                                    st.dataframe(res["data"], use_container_width=True)
                                    
                        elif qa_source == "PDF Document":
                            pages = st.session_state.doc_pages
                            full_text = st.session_state.doc_text
                            if llm_enabled:
                                if not api_key:
                                    st.error("Please enter your API Key in the sidebar to run LLM queries.")
                                else:
                                    res = search_document_llm(full_text, question_to_send, provider, api_key)
                                    st.markdown("### Answer:")
                                    st.markdown(res["answer"])
                            else:
                                res = search_document_offline(pages, question_to_send)
                                st.markdown("### Answer:")
                                st.markdown(res["answer"])

    # ----------------- TAB: EXECUTIVE SUMMARY -----------------
    with tab_summary:
        st.subheader("📝 Executive Dashboard Report")
        st.markdown("This section aggregates findings from all active structured audits and document parses.")
        
        dq = st.session_state.data_quality_results
        metrics = st.session_state.data_metrics
        doc_res = st.session_state.doc_results
        doc_name = st.session_state.doc_name
        
        report_md = generate_executive_report(dq, metrics, doc_res, doc_name)
        
        st.markdown("---")
        # Render the markdown inside the app beautifully
        st.markdown(report_md, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Download button
        st.download_button(
            label="📥 Download Report (.md)",
            data=report_md,
            file_name="executive_insights_report.md",
            mime="text/markdown",
            use_container_width=True
        )
