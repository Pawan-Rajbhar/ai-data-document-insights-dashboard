import pytest
import pandas as pd
import numpy as np
from modules.data_quality import check_data_quality

def test_perfect_dataframe():
    # Create a clean dataframe with no issues
    df = pd.DataFrame({
        "Transaction ID": ["TXN001", "TXN002", "TXN003"],
        "Date": ["2026-06-01", "2026-06-02", "2026-06-03"],
        "Quantity": [2, 5, 10],
        "Price per Unit": [10.0, 20.0, 5.0],
        "Total Amount": [20.0, 100.0, 50.0],
        "Category": ["Electronics", "Clothing", "Home"]
    })
    
    dq = check_data_quality(df)
    assert dq["score"] == 100
    assert dq["rating"] == "Excellent"
    assert len(dq["issues_summary"]) == 0

def test_missing_values_deduction():
    # Create dataframe with high missing values in one column (e.g. 50% missingness)
    df = pd.DataFrame({
        "Transaction ID": ["TXN001", "TXN002", "TXN003", "TXN004"],
        "Date": ["2026-06-01", "2026-06-02", "2026-06-03", "2026-06-04"],
        "Customer ID": ["CUST1", np.nan, np.nan, "CUST2"], # 50% missing
        "Quantity": [2, 5, 10, 1]
    })
    
    dq = check_data_quality(df)
    # Deduct 5 points because Customer ID has >5% missing values
    assert dq["score"] == 95
    assert "missing_values" in dq["detailed_findings"]
    assert dq["detailed_findings"]["missing_values"]["Customer ID"] == 2

def test_duplicate_records_deduction():
    df = pd.DataFrame({
        "Transaction ID": ["TXN001", "TXN001", "TXN003"],
        "Date": ["2026-06-01", "2026-06-01", "2026-06-03"],
        "Quantity": [2, 2, 10]
    })
    
    dq = check_data_quality(df)
    # Deduct 10 points for duplicate rows
    assert dq["score"] == 90
    assert dq["detailed_findings"]["duplicates_count"] == 1

def test_calculation_mismatch_deduction():
    df = pd.DataFrame({
        "Transaction ID": ["TXN001", "TXN002", "TXN003"],
        "Quantity": [2, 3, 4],
        "Price per Unit": [10.0, 20.0, 5.0],
        "Total Amount": [20.0, 65.0, 20.0] # Row index 1 is incorrect (3 * 20 = 60, but got 65)
    })
    
    dq = check_data_quality(df)
    # Deduct 10 points for calculation mismatches
    assert dq["score"] == 90
    assert any("Calculation Integrity Check" in c["name"] and c["status"] == "Fail" for c in dq["checks"])
