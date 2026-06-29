from typing import Dict, Any, Optional

def generate_executive_report(
    data_quality_results: Optional[Dict[str, Any]],
    data_metrics: Optional[Dict[str, Any]],
    doc_results: Optional[Dict[str, Any]],
    doc_filename: Optional[str] = None
) -> str:
    """
    Creates a unified executive summary markdown report combining structured data audits and unstructured document extractions.
    """
    report = []
    report.append("# Executive Data & Document Insights Report")
    report.append(f"**Generated on:** June 29, 2026") # Can be hardcoded or dynamic, using fixed date from prompt for consistency
    report.append("\n---\n")

    # 1. Structured Data Section
    if data_quality_results:
        report.append("## 1. Dataset Quality & Analytics Audit")
        
        # Quality Summary Card
        score = data_quality_results.get("score", 100)
        rating = data_quality_results.get("rating", "N/A")
        
        report.append(f"### Data Trust Score: **{score}/100** ({rating})")
        
        # Summary description
        if score >= 90:
            report.append("> [!NOTE]\n> The analyzed dataset has excellent quality and is highly reliable for direct business operations.")
        elif score >= 75:
            report.append("> [!NOTE]\n> The analyzed dataset has good quality, but includes minor issues that should be verified.")
        elif score >= 50:
            report.append("> [!WARNING]\n> **Needs Review:** The dataset contains multiple formatting, calculation, or outlier issues. Proceed with caution.")
        else:
            report.append("> [!CAUTION]\n> **High Risk:** The dataset has significant anomalies (e.g. math mismatches, duplicate records, outliers). Manual cleaning is strongly recommended.")
            
        report.append("\n**Key Findings & Issues:**")
        issues = data_quality_results.get("issues_summary", [])
        if issues:
            for issue in issues:
                report.append(f"- :warning: {issue}")
        else:
            report.append("- :white_check_mark: No critical quality issues detected.")
            
        # Analytics KPIs
        if data_metrics:
            report.append("\n**Key Business Metrics:**")
            total_records = data_metrics.get("total_records", 0)
            report.append(f"- **Total Transactions:** {total_records:,}")
            
            revenue = data_metrics.get("total_revenue")
            if revenue is not None:
                report.append(f"- **Estimated Total Revenue:** ${revenue:,.2f}")
                
            aov = data_metrics.get("aov")
            if aov is not None:
                report.append(f"- **Average Order Value (AOV):** ${aov:,.2f}")
                
            qty = data_metrics.get("total_quantity")
            if qty is not None:
                report.append(f"- **Total Quantity Sold:** {qty:,}")
                
            top_cat = data_metrics.get("top_category", "N/A")
            report.append(f"- **Top-Performing Product Category:** {top_cat}")
            
        report.append("\n---\n")

    # 2. Unstructured Document Section
    if doc_results:
        doc_title = doc_filename or "Uploaded PDF"
        report.append(f"## 2. Document Extraction Summary: {doc_title}")
        
        report.append("\n**Extracted Terms:**")
        report.append(f"- **Customer / Party Name:** {doc_results.get('customer', 'Not detected')}")
        report.append(f"- **Document Value / Price:** {doc_results.get('value', 'Not detected')}")
        report.append(f"- **Effective Date:** {doc_results.get('effective_date', 'Not detected')}")
        report.append(f"- **Expiration / Renewal Date:** {doc_results.get('expiration_date', 'Not detected')}")
        report.append(f"- **Payment Terms:** {doc_results.get('payment_terms', 'Not detected')}")
        report.append(f"- **Governing Jurisdiction:** {doc_results.get('governing_law', 'Not detected')}")
        
        # Risk Flags
        risks = doc_results.get("risks", [])
        if risks:
            report.append("\n**Critical Terms & Commercial Risks for Review:**")
            for r in risks:
                lvl = r["risk_level"].upper()
                report.append(f"- **[{lvl}] {r['topic']}:** {r['description']}")
        else:
            report.append("\n- :white_check_mark: No critical risk terms or auto-renewal conditions flagged.")
            
        report.append("\n---\n")

    # 3. Action Recommendations
    report.append("## 3. Human Review Recommendations")
    report.append("Based on the audits conducted above, the following manual reviews are recommended:")
    
    rec_count = 1
    if data_quality_results and data_quality_results.get("score", 100) < 90:
        report.append(f"{rec_count}. **Data Quality Remediation:** Address the flagged discrepancies (outliers, missing keys, or math errors) before importing this data into production database or accounting software.")
        rec_count += 1
        
    if doc_results and doc_results.get("risks"):
        report.append(f"{rec_count}. **Contract Expiry & Renewal Tracking:** Program the flagged expiration date and auto-renewal notice deadline into the company calendar to avoid automatic commercial commitments.")
        rec_count += 1
        
    if doc_results and doc_results.get("customer") == "Not detected":
        report.append(f"{rec_count}. **Verify Contract Counterparty:** The system was unable to identify the customer's legal name. Verify the document's header or signature section manually.")
        rec_count += 1
        
    report.append(f"{rec_count}. **Final Approver Review:** The manager/analyst should perform a standard manual scan of the summaries to verify accuracy before finalizing the reporting file.")
    
    return "\n".join(report)
