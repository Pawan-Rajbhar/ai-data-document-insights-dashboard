import pytest
from modules.document_extractor import extract_key_fields

def test_contract_extraction_logic():
    sample_contract_text = """
    SERVICE AGREEMENT & CONTRACT
    Contract Reference: AGR-2026-9921
    Effective Date: July 01, 2026
    
    1. PARTIES
    This Agreement is entered into by and between Global Cargo Solutions Pty Ltd (the "Customer")
    and WiseTech Consulting Services (the "Service Provider").
    
    2. TERM & RENEWAL
    2.1 Initial Term: This Agreement shall commence on the Effective Date (July 01, 2026) and continue for a period
    of twelve (12) months, terminating on June 30, 2027 (the "Initial Term").
    2.2 Automatic Renewal: This Agreement shall automatically renew for successive one (1) year periods.
    
    3. FEES AND COMPENSATION
    The Customer shall pay the Service Provider a flat annual retainer fee of $85,000.00 AUD, payable in quarterly installments.
    Late payments are subject to a fee of 1.5% per month.
    
    4. GOVERNING LAW
    This Agreement shall be construed, interpreted, and governed in accordance with the laws of the State of New South Wales, Australia.
    """
    
    findings = extract_key_fields(sample_contract_text)
    
    # Assertions
    assert findings["customer"] == "Global Cargo Solutions Pty Ltd"
    assert findings["value"] == "$85,000.00 AUD"
    assert findings["effective_date"] == "July 01, 2026"
    assert findings["expiration_date"] == "June 30, 2027"
    assert findings["governing_law"] == "New South Wales"
    
    # Assert risks are flagged
    risks = findings["risks"]
    topics = [r["topic"] for r in risks]
    assert "Automatic Renewal" in topics
    assert "Late Payment Penalty" in topics
    
def test_quotation_extraction_logic():
    sample_quote_text = """
    PRICE QUOTATION
    Quotation Number: QT-2026-0894
    Date: June 15, 2026
    Valid Until: September 15, 2026
    
    Customer Details
    Prepared For: Acme Logistics Solutions Ltd
    Contact Person: Johnathan Davis
    
    Financial Quote
    Warehouse Layout Analysis: $15,000.00
    Throughput Audit: $7,500.00
    Total Quotation Value: $30,000.00
    
    Terms and Conditions
    1. Payment Terms: 50% deposit due upon signing; 50% net 30 days post completion.
    2. Validity: All rates quoted are fixed until the expiration date of September 15, 2026.
    3. Governing Law: This quotation shall be governed by the laws of New South Wales, Australia.
    """
    
    findings = extract_key_fields(sample_quote_text)
    
    assert findings["customer"] == "Acme Logistics Solutions Ltd"
    assert findings["value"] == "$30,000.00"
    assert findings["effective_date"] == "Not detected" # Quotation has "Date", not "Effective Date"
    assert findings["expiration_date"] == "September 15, 2026"
    assert "net 30" in findings["payment_terms"].lower()
    assert findings["governing_law"] == "New South Wales"
