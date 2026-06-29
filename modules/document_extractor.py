import re
from typing import Dict, Any, List

def extract_key_fields(text: str) -> Dict[str, Any]:
    """
    Parses PDF text using regex and heuristics to extract contract/quotation terms.
    """
    findings = {}
    
    # 1. Customer Name
    customer = None
    # Quotation Prepared For
    cust_match = re.search(r'(?:Prepared For|Client|Customer):\s*([^\n\r]+)', text, re.IGNORECASE)
    if cust_match:
        customer = cust_match.group(1).strip()
    else:
        # Contract Parties pattern: "between [PartyA] and [PartyB]"
        parties_match = re.search(r'between\s+([^\n,]+?)\s+\(the\s+["\']Customer["\']\)', text, re.IGNORECASE)
        if parties_match:
            customer = parties_match.group(1).strip()
        else:
            # Secondary check for parties
            secondary_parties = re.search(r'between\s+([^\n,]+?)\s+and\s+([^\n,]+?)\s+\(the\s+["\']Service Provider["\']\)', text, re.IGNORECASE)
            if secondary_parties:
                customer = secondary_parties.group(1).strip()
                
    findings["customer"] = customer or "Not detected"

    # 2. Value (Price/Fees)
    doc_value = None
    # Match for "Total Quotation Value", "fee of", or currency formats
    value_match = re.search(r'(?:Total Quotation Value|retainer fee of|fee of|Total Value):\s*([^\n\r]+)', text, re.IGNORECASE)
    if value_match:
        doc_value = value_match.group(1).strip()
    else:
        # Generic match for dollar values in text
        all_dollars = re.findall(r'\$[\d,]+\.\d{2}(?:\s*[A-Z]{3})?', text)
        if all_dollars:
            # Grab the largest amount, or the last one (often the total in tables)
            # Remove symbols to parse float
            clean_vals = []
            for val in all_dollars:
                num_str = re.sub(r'[^\d.]', '', val)
                try:
                    clean_vals.append((float(num_str), val))
                except ValueError:
                    pass
            if clean_vals:
                # Often, the contract contains multiple sums. For Acme Quotation: $30,000.00 is total.
                # For Global Cargo contract: $85,000.00.
                # Let's sort by float value and pick the highest.
                clean_vals.sort(reverse=True)
                doc_value = clean_vals[0][1]
                
    findings["value"] = doc_value or "Not detected"

    # 3. Key Dates
    # Effective Date
    eff_match = re.search(r'(?:Effective Date|Commence on the Effective Date)\s*:?\s*([A-Za-z]+ \d{1,2}, \d{4}|\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})', text, re.IGNORECASE)
    if not eff_match:
        # Fallback search for date format after "Effective Date"
        eff_match = re.search(r'Effective Date.*?(July \d{2}, \d{4}|July \d{1}, \d{4}|\d{2}/\d{2}/\d{4})', text, re.DOTALL | re.IGNORECASE)
    findings["effective_date"] = eff_match.group(1).strip() if eff_match else "Not detected"

    # Expiration / Valid Until / Term Date
    exp_match = re.search(r'(?:Valid Until|Expiry Date|terminating on)\s*:?\s*([A-Za-z]+ \d{1,2}, \d{4}|\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})', text, re.IGNORECASE)
    if not exp_match:
        exp_match = re.search(r'expiration date of\s*([A-Za-z]+ \d{1,2}, \d{4})', text, re.IGNORECASE)
    findings["expiration_date"] = exp_match.group(1).strip() if exp_match else "Not detected"

    # 4. Payment Terms
    pay_match = re.search(r'(?:Payment Terms|Invoices shall be paid within):\s*([^\n.]+)', text, re.IGNORECASE)
    if pay_match:
        findings["payment_terms"] = pay_match.group(1).strip()
    else:
        # Heuristic keywords
        if "net 30" in text.lower():
            findings["payment_terms"] = "Net 30 Days"
        elif "net 60" in text.lower():
            findings["payment_terms"] = "Net 60 Days"
        elif "due upon signing" in text.lower():
            findings["payment_terms"] = "Due upon signing / Deposit required"
        else:
            findings["payment_terms"] = "Not detected"

    # 5. Governing Law
    gov_match = re.search(r'(?:governed by the laws of|accordance with the laws of)\s+(?:the State of\s+)?([A-Za-z\s]+?)(?:,|$|\.)', text, re.IGNORECASE)
    findings["governing_law"] = gov_match.group(1).strip() if gov_match else "Not detected"

    # 6. Risk Checklist & Flags
    risks = []
    
    # Auto-renewal check
    if re.search(r'automatically renew|automatic renewal', text, re.IGNORECASE):
        renew_notice = re.search(r'(?:notice of non-renewal.*?prior to the expiration of the current term|at least\s+(\d+)\s+days)', text, re.IGNORECASE)
        notice_str = f" ({renew_notice.group(0)})" if renew_notice else ""
        risks.append({
            "topic": "Automatic Renewal",
            "risk_level": "Warning",
            "description": f"Contract automatically renews. Requires active termination notice{notice_str}."
        })
        
    # Late payment penalty check
    if re.search(r'late payment|penalty|interest rate|fee of \d', text, re.IGNORECASE):
        penalty_match = re.search(r'(?:late payments are subject to a fee of|interest.*?of|fee of)\s*([^\n.]+)', text, re.IGNORECASE)
        penalty_str = f": {penalty_match.group(1).strip()}" if penalty_match else ""
        risks.append({
            "topic": "Late Payment Penalty",
            "risk_level": "Warning",
            "description": f"Interest or penalties apply to late payments{penalty_str}."
        })

    # Termination for convenience notice period
    convenience_match = re.search(r'terminate.*?convenience.*?(\d+\s+days|\d+\s+months)', text, re.IGNORECASE)
    if convenience_match:
        risks.append({
            "topic": "Termination for Convenience",
            "risk_level": "Info",
            "description": f"Allows termination for convenience with a notice period of {convenience_match.group(1)}."
        })

    findings["risks"] = risks
    return findings
