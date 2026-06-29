import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_csv_data(filepath):
    print("Generating synthetic retail sales CSV data...")
    np.random.seed(42)
    n_rows = 200
    
    # 1. Base transaction fields
    transaction_ids = [f"TXN{1000 + i:04d}" for i in range(n_rows)]
    
    # Generate dates over the past 30 days
    base_date = datetime(2026, 6, 1)
    dates = [base_date + timedelta(days=int(np.random.randint(0, 30)), hours=int(np.random.randint(8, 20))) for _ in range(n_rows)]
    date_strs = [d.strftime("%Y-%m-%d %H:%M:%S") for d in dates]
    
    # Customer IDs (some missing)
    customer_ids = [f"CUST{np.random.randint(100, 300):03d}" for _ in range(n_rows)]
    for i in range(10): # 5% missing
        customer_ids[np.random.randint(0, n_rows)] = np.nan
        
    # Genders (with casing and whitespace inconsistencies)
    genders_pool = ["Male", "Female", "male", "female", "Male ", "Female "]
    genders = [np.random.choice(genders_pool, p=[0.45, 0.45, 0.03, 0.03, 0.02, 0.02]) for _ in range(n_rows)]
    
    # Ages (with some outliers)
    ages = []
    for _ in range(n_rows):
        rand = np.random.random()
        if rand < 0.02:
            # Outlier under 0 or over 100
            ages.append(np.random.choice([-5, 125, 150]))
        else:
            ages.append(int(np.random.randint(18, 75)))
            
    # Product categories (with inconsistent naming)
    categories_pool = ["Electronics", "Clothing", "Home & Kitchen", "electronics", "CLOTHING", "Home & kitchen "]
    categories = [np.random.choice(categories_pool, p=[0.4, 0.3, 0.2, 0.04, 0.03, 0.03]) for _ in range(n_rows)]
    
    # Quantity (with some negative values)
    quantities = []
    for _ in range(n_rows):
        if np.random.random() < 0.03:
            quantities.append(-1 * np.random.randint(1, 5))
        else:
            quantities.append(int(np.random.randint(1, 10)))
            
    # Price per unit (some negative/zero prices)
    prices = []
    for _ in range(n_rows):
        if np.random.random() < 0.02:
            prices.append(-25.0 if np.random.random() < 0.5 else 0.0)
        else:
            prices.append(round(float(np.random.uniform(10.0, 500.0)), 2))
            
    # Total Amount (some calculation mismatches)
    total_amounts = []
    for q, p in zip(quantities, prices):
        actual = q * p
        if np.random.random() < 0.05:
            # Introduce a calculation error
            total_amounts.append(round(actual + np.random.choice([-10.0, 15.0, 5.0]), 2))
        else:
            total_amounts.append(round(actual, 2))
            
    # Construct DataFrame
    df = pd.DataFrame({
        "Transaction ID": transaction_ids,
        "Date": date_strs,
        "Customer ID": customer_ids,
        "Gender": genders,
        "Age": ages,
        "Product Category": categories,
        "Quantity": quantities,
        "Price per Unit": prices,
        "Total Amount": total_amounts
    })
    
    # 2. Add some duplicate rows (e.g. 5 duplicate rows)
    duplicates = df.sample(n=5, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)
    
    # 3. Add some future/invalid date formats
    df.loc[10, "Date"] = "2028-12-31 12:00:00" # Future date
    df.loc[25, "Date"] = "06/15/2026" # Different date format
    df.loc[50, "Date"] = "invalid_date_string" # Invalid date
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"Generated CSV with {len(df)} rows at: {filepath}")

def generate_pdf_quotation(filepath):
    print("Generating synthetic quotation PDF...")
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
    except ImportError:
        print("ReportLab not installed yet. Skipping PDF generation.")
        return

    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=15
    )
    section_heading = ParagraphStyle(
        'SecHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=12,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8
    )
    bold_body = ParagraphStyle(
        'BoldBody',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    story = []
    
    # Header
    story.append(Paragraph("PRICE QUOTATION", title_style))
    story.append(Paragraph("<b>Quotation Number:</b> QT-2026-0894<br/><b>Date:</b> June 15, 2026<br/><b>Valid Until:</b> September 15, 2026", body_style))
    story.append(Spacer(1, 15))
    
    # Parties
    story.append(Paragraph("Customer Details", section_heading))
    party_data = [
        [Paragraph("<b>Prepared For:</b>", body_style), Paragraph("Acme Logistics Solutions Ltd", bold_body)],
        [Paragraph("<b>Contact Person:</b>", body_style), Paragraph("Johnathan Davis (Director of Operations)", body_style)],
        [Paragraph("<b>Email Address:</b>", body_style), Paragraph("jdavis@acmelogistics.example.com", body_style)],
        [Paragraph("<b>Prepared By:</b>", body_style), Paragraph("WiseTech Consulting Services", body_style)]
    ]
    t_parties = Table(party_data, colWidths=[120, 300])
    t_parties.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_parties)
    story.append(Spacer(1, 15))
    
    # Scope of work
    story.append(Paragraph("Scope of Services", section_heading))
    scope_text = (
        "WiseTech Consulting Services agrees to provide standard warehouse optimization analysis, "
        "including layout design, throughput auditing, and implementation of a tracking system. "
        "The services will be completed over an estimated 8-week period starting July 1, 2026."
    )
    story.append(Paragraph(scope_text, body_style))
    story.append(Spacer(1, 10))
    
    # Pricing Table
    story.append(Paragraph("Financial Quote", section_heading))
    price_data = [
        ["Description", "Qty", "Unit Price", "Total Price"],
        ["Warehouse Layout & Flow Mapping Analysis", "1", "$15,000.00", "$15,000.00"],
        ["Throughput & Bottleneck Audit Report", "1", "$7,500.00", "$7,500.00"],
        ["On-site Implementation Assistance (Days)", "10", "$1,200.00", "$12,000.00"],
        ["Subtotal", "", "", "$34,500.00"],
        ["Discount (Bundled Package)", "", "", "-$4,500.00"],
        ["Total Quotation Value", "", "", "$30,000.00"]
    ]
    t_price = Table(price_data, colWidths=[240, 40, 90, 110])
    t_price.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#F1F5F9')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('ALIGN', (1,0), (-1,-1), 'RIGHT'),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('BACKGROUND', (0,4), (-1,-1), colors.HexColor('#F8FAFC')),
        ('FONTNAME', (0,6), (-1,6), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,6), (-1,6), colors.HexColor('#0F172A')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_price)
    story.append(Spacer(1, 15))
    
    # Key Terms
    story.append(Paragraph("Terms and Conditions", section_heading))
    story.append(Paragraph("1. <b>Payment Terms:</b> 50% deposit due upon signing; 50% net 30 days post completion.", body_style))
    story.append(Paragraph("2. <b>Validity:</b> All rates quoted are fixed until the expiration date of September 15, 2026.", body_style))
    story.append(Paragraph("3. <b>Governing Law:</b> This quotation and subsequent agreement shall be governed by the laws of New South Wales, Australia.", body_style))
    
    doc.build(story)
    print(f"Generated PDF Quotation at: {filepath}")

def generate_pdf_contract(filepath):
    print("Generating synthetic contract PDF...")
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
    except ImportError:
        print("ReportLab not installed yet. Skipping PDF generation.")
        return

    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=15
    )
    section_heading = ParagraphStyle(
        'SecHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=12,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8
    )

    story = []
    
    story.append(Paragraph("SERVICE AGREEMENT & CONTRACT", title_style))
    story.append(Paragraph("<b>Contract Reference:</b> AGR-2026-9921<br/><b>Effective Date:</b> July 01, 2026", body_style))
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("1. PARTIES", section_heading))
    story.append(Paragraph(
        "This Agreement is entered into as of the Effective Date, by and between "
        "<b>Global Cargo Solutions Pty Ltd</b> (the \"Customer\"), having its principal place of business at 12 York St, Sydney, Australia, "
        "and <b>WiseTech Consulting Services</b> (the \"Service Provider\"), having its principal place of business at 350 George St, Sydney, Australia.",
        body_style
    ))
    
    story.append(Paragraph("2. TERM & RENEWAL", section_heading))
    story.append(Paragraph(
        "<b>2.1 Initial Term:</b> This Agreement shall commence on the Effective Date (July 01, 2026) and continue for a period "
        "of twelve (12) months, terminating on June 30, 2027 (the \"Initial Term\").",
        body_style
    ))
    story.append(Paragraph(
        "<b>2.2 Automatic Renewal:</b> Upon completion of the Initial Term, this Agreement shall automatically renew for successive "
        "one (1) year periods (each a \"Renewal Term\") unless either Party provides written notice of non-renewal to the other Party "
        "at least ninety (90) days prior to the expiration of the current term.",
        body_style
    ))
    
    story.append(Paragraph("3. FEES AND COMPENSATION", section_heading))
    story.append(Paragraph(
        "The Customer shall pay the Service Provider a flat annual retainer fee of <b>$85,000.00 AUD</b>, payable in quarterly installments "
        "of $21,250.00. Invoices shall be paid within thirty (30) days from the invoice date (Net 30). Late payments are subject to a fee of 1.5% per month.",
        body_style
    ))
    
    story.append(Paragraph("4. TERMINATION", section_heading))
    story.append(Paragraph(
        "Either Party may terminate this Agreement immediately for cause if the other Party commits a material breach and fails to cure "
        "such breach within thirty (30) days of receipt of written notice. Alternatively, either Party may terminate this contract "
        "for convenience by providing ninety (90) days written notice to the other party.",
        body_style
    ))
    
    story.append(Paragraph("5. CONFIDENTIALITY", section_heading))
    story.append(Paragraph(
        "Each party agrees to maintain the confidentiality of all proprietary or non-public business information, trade secrets, "
        "and technical data disclosed by the other party during the term of this agreement. This obligation survives termination for five (5) years.",
        body_style
    ))
    
    story.append(Paragraph("6. GOVERNING LAW", section_heading))
    story.append(Paragraph(
        "This Agreement shall be construed, interpreted, and governed in accordance with the laws of the State of New South Wales, Australia, "
        "without regard to conflict of law principles.",
        body_style
    ))
    
    doc.build(story)
    print(f"Generated PDF Contract at: {filepath}")

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sample_dir = os.path.join(base_dir, "sample_data")
    os.makedirs(sample_dir, exist_ok=True)
    
    csv_path = os.path.join(sample_dir, "retail_sales_sample.csv")
    quote_path = os.path.join(sample_dir, "sample_quotation.pdf")
    contract_path = os.path.join(sample_dir, "sample_contract.pdf")
    
    generate_csv_data(csv_path)
    generate_pdf_quotation(quote_path)
    generate_pdf_contract(contract_path)
    print("\nAll synthetic sample data generated successfully!")

if __name__ == "__main__":
    main()
