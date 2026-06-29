import os
import pandas as pd
import numpy as np

def load_data_file(file_obj, filename: str) -> pd.DataFrame:
    """
    Loads an uploaded file (CSV or Excel) into a pandas DataFrame.
    """
    _, ext = os.path.splitext(filename.lower())
    
    if ext == '.csv':
        # Load CSV
        df = pd.read_csv(file_obj)
    elif ext in ['.xlsx', '.xls']:
        # Load Excel
        df = pd.read_excel(file_obj)
    else:
        raise ValueError(f"Unsupported file format: {ext}. Please upload a CSV or Excel file.")
    
    return df

def infer_column_types(df: pd.DataFrame) -> dict:
    """
    Infers the conceptual types of each column (numeric, datetime, categorical, other).
    Returns a dictionary mapping column names to their inferred types.
    """
    types_map = {}
    for col in df.columns:
        # Check if datetime
        if df[col].dtype == 'object':
            # Try to convert a sample to datetime to see if it works
            sample = df[col].dropna().head(10)
            if not sample.empty:
                try:
                    pd.to_datetime(sample, errors='raise')
                    types_map[col] = 'datetime'
                    continue
                except (ValueError, TypeError):
                    pass
        
        # Check if numeric
        if pd.api.types.is_numeric_dtype(df[col]):
            # If binary or low cardinality integers, it could be categorical/id, but keep as numeric for now
            types_map[col] = 'numeric'
        elif df[col].dtype == 'object' or pd.api.types.is_categorical_dtype(df[col]):
            # Check cardinality
            unique_ratio = df[col].nunique() / len(df) if len(df) > 0 else 1
            if unique_ratio > 0.95 and df[col].astype(str).str.startswith('TXN').any():
                types_map[col] = 'id'
            elif unique_ratio > 0.95 and df[col].astype(str).str.startswith('CUST').any():
                types_map[col] = 'id'
            else:
                types_map[col] = 'categorical'
        else:
            types_map[col] = 'other'
            
    return types_map
