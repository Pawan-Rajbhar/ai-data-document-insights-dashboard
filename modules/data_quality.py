import pandas as pd
import numpy as np
import re
from typing import Dict, Any, List
from datetime import datetime

def check_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Evaluates the quality of a DataFrame and returns a score and check details.
    """
    score = 100
    checks = []
    issues_summary = []
    detailed_findings = {}

    # 1. Missing Values Check
    missing_pct = df.isnull().mean() * 100
    missing_cols = missing_pct[missing_pct > 0]
    high_missing_cols = missing_pct[missing_pct > 5.0]
    
    missing_deduction = min(len(high_missing_cols) * 5, 25)
    score -= missing_deduction
    
    missing_details = []
    for col, pct in missing_cols.items():
        missing_details.append(f"Column '{col}' has {df[col].isnull().sum()} missing values ({pct:.2f}%)")
    
    checks.append({
        "name": "Missing Values Check",
        "status": "Pass" if len(high_missing_cols) == 0 else "Fail",
        "severity": "Warning" if len(missing_cols) > 0 else "Info",
        "details": f"Found missing values in {len(missing_cols)} column(s). " + 
                   (f"Deducted {missing_deduction} pts because {len(high_missing_cols)} column(s) exceed 5% missingness." if missing_deduction > 0 else "No deduction since all columns are under 5% missing."),
        "deduction": missing_deduction,
        "items": missing_details
    })
    if len(high_missing_cols) > 0:
        issues_summary.append("High percentage of missing values in columns: " + ", ".join(high_missing_cols.index))
    
    detailed_findings["missing_values"] = {col: df[col].isnull().sum() for col in missing_cols.index}

    # 2. Duplicate Rows Check
    n_duplicates = df.duplicated().sum()
    duplicate_deduction = 10 if n_duplicates > 0 else 0
    score -= duplicate_deduction
    
    checks.append({
        "name": "Duplicate Records Check",
        "status": "Pass" if n_duplicates == 0 else "Fail",
        "severity": "Warning" if n_duplicates > 0 else "Info",
        "details": f"Found {n_duplicates} duplicate row(s) out of {len(df)}." +
                   (f" Deducted {duplicate_deduction} pts." if duplicate_deduction > 0 else ""),
        "deduction": duplicate_deduction,
        "items": [f"Row index {i} is a duplicate" for i in df[df.duplicated()].index[:10]] # Limit to first 10 for view
    })
    if n_duplicates > 0:
        issues_summary.append(f"Contains {n_duplicates} duplicate row(s)")
        
    detailed_findings["duplicates_count"] = int(n_duplicates)

    # 3. Numeric Outliers Check
    outlier_details = []
    outlier_count_total = 0
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    high_outlier_cols = []
    
    # We ignore standard columns that represent IDs (e.g. 'ID', 'Transaction ID')
    ignore_outlier_pattern = re.compile(r'(id|key|txn|transaction|code|zip|phone)', re.IGNORECASE)
    cols_to_check = [c for c in numeric_cols if not ignore_outlier_pattern.search(c)]
    
    for col in cols_to_check:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        if iqr > 0:
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
            n_outliers = len(outliers)
            if n_outliers > 0:
                pct_outliers = (n_outliers / len(df)) * 100
                outlier_count_total += n_outliers
                outlier_details.append(f"Column '{col}' has {n_outliers} outliers ({pct_outliers:.2f}%) outside bounds [{lower_bound:.2f}, {upper_bound:.2f}]")
                if pct_outliers > 5.0:
                    high_outlier_cols.append(col)
                    
    outlier_deduction = 10 if len(high_outlier_cols) > 0 else 0
    score -= outlier_deduction
    
    checks.append({
        "name": "Outlier Detection Check",
        "status": "Pass" if len(high_outlier_cols) == 0 else "Fail",
        "severity": "Warning" if len(high_outlier_cols) > 0 else "Info",
        "details": f"Found outliers in {len(outlier_details)} column(s). " + 
                   (f"Deducted {outlier_deduction} pts because columns {high_outlier_cols} exceeded 5% outlier threshold." if outlier_deduction > 0 else "No deduction since outliers are within normal limits."),
        "deduction": outlier_deduction,
        "items": outlier_details
    })
    if len(high_outlier_cols) > 0:
        issues_summary.append("Severe outliers (>5% of rows) in columns: " + ", ".join(high_outlier_cols))
        
    detailed_findings["outliers"] = outlier_details

    # 4. Calculation Validation (e.g. Quantity * Price = Total)
    calc_deduction = 0
    calc_details = []
    
    qty_col = next((c for c in df.columns if re.search(r'\b(qty|quantity)\b', c, re.IGNORECASE)), None)
    price_col = next((c for c in df.columns if re.search(r'\b(price|rate|unit_price|unitprice)\b', c, re.IGNORECASE)), None)
    total_col = next((c for c in df.columns if re.search(r'\b(total|amount|total_amount|totalamount)\b', c, re.IGNORECASE)), None)
    
    if qty_col and price_col and total_col:
        # Check calculation with 0.05 tolerance for rounding
        expected_total = df[qty_col] * df[price_col]
        mismatch_mask = (df[total_col] - expected_total).abs() > 0.05
        # Filter out rows where quantities/prices are NaN
        mismatch_mask = mismatch_mask & df[qty_col].notnull() & df[price_col].notnull() & df[total_col].notnull()
        n_mismatches = mismatch_mask.sum()
        
        if n_mismatches > 0:
            calc_deduction = 10
            score -= calc_deduction
            mismatch_examples = df[mismatch_mask].head(5)
            for idx, r in mismatch_examples.iterrows():
                calc_details.append(f"Row {idx} (ID: {r.get('Transaction ID', idx)}): expected {r[qty_col]} * {r[price_col]} = {r[qty_col]*r[price_col]:.2f}, but got {r[total_col]:.2f}")
            
            checks.append({
                "name": "Calculation Integrity Check",
                "status": "Fail",
                "severity": "Error",
                "details": f"Found {n_mismatches} mathematical discrepancies in formula `{qty_col} * {price_col} = {total_col}`. Deducted {calc_deduction} pts.",
                "deduction": calc_deduction,
                "items": calc_details
            })
            issues_summary.append(f"Mathematical discrepancies found in {n_mismatches} records")
        else:
            checks.append({
                "name": "Calculation Integrity Check",
                "status": "Pass",
                "severity": "Info",
                "details": f"Verified mathematical formula `{qty_col} * {price_col} = {total_col}` across all rows. No errors found.",
                "deduction": 0,
                "items": []
            })
    else:
        # Check if we can find any potential numeric relationship or skip
        checks.append({
            "name": "Calculation Integrity Check",
            "status": "Pass",
            "severity": "Info",
            "details": "Skipped calculation validation: Could not auto-detect matched quantity, unit price, and total columns.",
            "deduction": 0,
            "items": []
        })

    # 5. Date Validation
    date_col = next((c for c in df.columns if re.search(r'\b(date|time|timestamp)\b', c, re.IGNORECASE)), None)
    date_deduction = 0
    date_details = []
    
    if date_col:
        invalid_dates = 0
        future_dates = 0
        now = datetime.now()
        
        for idx, val in df[date_col].dropna().items():
            try:
                # Try parsing with pandas
                dt = pd.to_datetime(val)
                # If timezone aware, strip it for comparison
                if dt.tzinfo is not None:
                    dt = dt.tz_localize(None)
                if dt > now + pd.Timedelta(days=1):
                    future_dates += 1
                    if len(date_details) < 5:
                        date_details.append(f"Row {idx}: Future date '{val}' found.")
            except (ValueError, TypeError):
                invalid_dates += 1
                if len(date_details) < 5:
                    date_details.append(f"Row {idx}: Unparseable date format '{val}'.")
                    
        total_date_issues = invalid_dates + future_dates
        if total_date_issues > 0:
            date_deduction = 5
            score -= date_deduction
            checks.append({
                "name": "Date Range & Formatting Check",
                "status": "Fail",
                "severity": "Warning",
                "details": f"Found {total_date_issues} date issue(s) ({invalid_dates} invalid format, {future_dates} future dates). Deducted {date_deduction} pts.",
                "deduction": date_deduction,
                "items": date_details
            })
            if invalid_dates > 0:
                issues_summary.append(f"Contains {invalid_dates} malformed dates")
            if future_dates > 0:
                issues_summary.append(f"Contains {future_dates} future transaction dates")
        else:
            checks.append({
                "name": "Date Range & Formatting Check",
                "status": "Pass",
                "severity": "Info",
                "details": f"All date values in '{date_col}' are valid and historical.",
                "deduction": 0,
                "items": []
            })
    else:
        checks.append({
            "name": "Date Range & Formatting Check",
            "status": "Pass",
            "severity": "Info",
            "details": "Skipped date validation: No date column identified.",
            "deduction": 0,
            "items": []
        })

    # 6. Negative Values in Positive Fields Check
    neg_deduction = 0
    neg_details = []
    
    pos_only_pattern = re.compile(r'\b(quantity|qty|price|rate|amount|total|val|value)\b', re.IGNORECASE)
    cols_to_check_neg = [c for c in numeric_cols if pos_only_pattern.search(c)]
    
    neg_counts = {}
    for col in cols_to_check_neg:
        neg_mask = df[col] < 0
        n_neg = neg_mask.sum()
        if n_neg > 0:
            neg_counts[col] = n_neg
            neg_details.append(f"Column '{col}' has {n_neg} negative values (min: {df[col].min()})")
            
    if len(neg_counts) > 0:
        neg_deduction = 10
        score -= neg_deduction
        checks.append({
            "name": "Sign Consistency Check",
            "status": "Fail",
            "severity": "Warning",
            "details": f"Found negative values in positive-only columns ({', '.join(neg_counts.keys())}). Deducted {neg_deduction} pts.",
            "deduction": neg_deduction,
            "items": neg_details
        })
        issues_summary.append("Negative numbers in positive-only fields: " + ", ".join(neg_counts.keys()))
    else:
        checks.append({
            "name": "Sign Consistency Check",
            "status": "Pass",
            "severity": "Info",
            "details": "No negative values found in positive-only columns.",
            "deduction": 0,
            "items": []
        })

    # 7. Inconsistent Category Naming Check (Casing / Whitespace / Spelling)
    cat_deduction = 0
    cat_details = []
    
    cat_cols = df.select_dtypes(include=['object']).columns
    # Exclude ID, date, and general unique text columns
    exclude_cat_pattern = re.compile(r'(id|key|txn|transaction|date|time|timestamp|customer|email|phone|desc|address)', re.IGNORECASE)
    cols_to_check_cat = [c for c in cat_cols if not exclude_cat_pattern.search(c)]
    
    inconsistent_cols = []
    for col in cols_to_check_cat:
        raw_values = df[col].dropna().astype(str).unique()
        # Find values that are close: e.g. difference in trailing spaces or lowercase
        cleaned_values = {}
        for val in raw_values:
            cleaned = val.strip().lower()
            if cleaned not in cleaned_values:
                cleaned_values[cleaned] = []
            cleaned_values[cleaned].append(val)
            
        duplicates_found = {k: v for k, v in cleaned_values.items() if len(v) > 1}
        if len(duplicates_found) > 0:
            inconsistent_cols.append(col)
            for clean_key, original_vals in duplicates_found.items():
                cat_details.append(f"Column '{col}': Inconsistent representation of '{clean_key}' -> {original_vals}")
                
    if len(inconsistent_cols) > 0:
        cat_deduction = 5
        score -= cat_deduction
        checks.append({
            "name": "Category Casing & Spelling Check",
            "status": "Fail",
            "severity": "Warning",
            "details": f"Found inconsistent values in categorical columns ({', '.join(inconsistent_cols)}). Deducted {cat_deduction} pts.",
            "deduction": cat_deduction,
            "items": cat_details
        })
        issues_summary.append("Inconsistent category casings or whitespaces in columns: " + ", ".join(inconsistent_cols))
    else:
        checks.append({
            "name": "Category Casing & Spelling Check",
            "status": "Pass",
            "severity": "Info",
            "details": "All categorical columns show clean and consistent value syntax.",
            "deduction": 0,
            "items": []
        })

    # Clamp final score
    final_score = max(0, min(100, score))
    
    # Rating bands
    if final_score >= 90:
        rating = "Excellent"
    elif final_score >= 75:
        rating = "Good"
    elif final_score >= 50:
        rating = "Needs Review"
    else:
        rating = "High Risk"
        
    return {
        "score": final_score,
        "rating": rating,
        "checks": checks,
        "issues_summary": issues_summary,
        "detailed_findings": detailed_findings
    }
