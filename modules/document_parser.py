import os
from typing import Dict, Any, List

def extract_text_from_pdf(file_obj) -> Dict[str, Any]:
    """
    Extracts text and basic layout information page-by-page from an uploaded PDF file.
    """
    text_by_page = []
    full_text = ""
    tables = []
    
    # 1. Try pdfplumber
    try:
        import pdfplumber
        with pdfplumber.open(file_obj) as pdf:
            for idx, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                text_by_page.append({
                    "page_number": idx + 1,
                    "text": page_text
                })
                full_text += f"\n--- Page {idx + 1} ---\n{page_text}"
                
                # Check for tables
                page_tables = page.extract_tables()
                if page_tables:
                    for tbl in page_tables:
                        tables.append({
                            "page_number": idx + 1,
                            "data": tbl
                        })
                        
        return {
            "success": True,
            "method": "pdfplumber",
            "full_text": full_text.strip(),
            "pages": text_by_page,
            "tables": tables,
            "page_count": len(text_by_page)
        }
    except Exception as e:
        print(f"pdfplumber extraction failed: {str(e)}. Attempting PyPDF2 fallback...")
        
    # 2. Try PyPDF2 fallback
    try:
        import PyPDF2
        # Reset file pointer to beginning
        file_obj.seek(0)
        reader = PyPDF2.PdfReader(file_obj)
        page_count = len(reader.pages)
        
        for idx in range(page_count):
            page = reader.pages[idx]
            page_text = page.extract_text() or ""
            text_by_page.append({
                "page_number": idx + 1,
                "text": page_text
            })
            full_text += f"\n--- Page {idx + 1} ---\n{page_text}"
            
        return {
            "success": True,
            "method": "PyPDF2",
            "full_text": full_text.strip(),
            "pages": text_by_page,
            "tables": [],
            "page_count": page_count
        }
    except Exception as e2:
        return {
            "success": False,
            "method": "None",
            "error": f"Failed to extract text from PDF. pdfplumber: {str(e)}, PyPDF2: {str(e2)}",
            "full_text": "",
            "pages": [],
            "tables": [],
            "page_count": 0
        }
