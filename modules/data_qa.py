import pandas as pd
import numpy as np
import re
import os
from typing import Dict, Any, Tuple, Optional

def query_offline(df: pd.DataFrame, question: str) -> Dict[str, Any]:
    """
    Rule-based local search that parses keywords in the question and runs pandas queries.
    """
    q = question.lower().strip()
    
    # Identify key columns
    total_col = next((c for c in df.columns if re.search(r'\b(total|amount|total_amount|totalamount)\b', c, re.IGNORECASE)), None)
    qty_col = next((c for c in df.columns if re.search(r'\b(qty|quantity)\b', c, re.IGNORECASE)), None)
    price_col = next((c for c in df.columns if re.search(r'\b(price|rate|unit_price)\b', c, re.IGNORECASE)), None)
    cat_col = next((c for c in df.columns if re.search(r'\b(category|product_category|dept|department)\b', c, re.IGNORECASE)), None)
    age_col = next((c for c in df.columns if re.search(r'\b(age)\b', c, re.IGNORECASE)), None)
    gender_col = next((c for c in df.columns if re.search(r'\b(gender|sex)\b', c, re.IGNORECASE)), None)
    txn_col = next((c for c in df.columns if re.search(r'\b(transaction|txn|id)\b', c, re.IGNORECASE)), None)
    date_col = next((c for c in df.columns if re.search(r'\b(date|time|timestamp)\b', c, re.IGNORECASE)), None)
    
    # 1. Total revenue / Sales
    if any(kw in q for kw in ["total revenue", "total sales", "how much money", "gross revenue", "sales sum"]):
        if total_col and pd.api.types.is_numeric_dtype(df[total_col]):
            total = df[df[total_col] > 0][total_col].sum()
            return {
                "matched": True,
                "answer": f"The total revenue generated from sales (excluding negative figures) is **${total:,.2f}**.",
                "data": pd.DataFrame({"Metric": ["Total Revenue"], "Value": [f"${total:,.2f}"]})
            }
        return {"matched": True, "answer": "Total sales column could not be identified or is not numeric.", "data": None}
        
    # 2. Row count / Transactions count
    if any(kw in q for kw in ["how many transactions", "number of rows", "total records", "how many records", "how many sales"]):
        count = len(df)
        return {
            "matched": True,
            "answer": f"There are a total of **{count:,}** transaction records in the dataset.",
            "data": pd.DataFrame({"Metric": ["Transaction Count"], "Value": [f"{count:,}"]})
        }
        
    # 3. Average purchase size / AOV
    if any(kw in q for kw in ["average spend", "average transaction", "average sales", "aov", "average purchase"]):
        if total_col and pd.api.types.is_numeric_dtype(df[total_col]):
            avg = df[df[total_col] > 0][total_col].mean()
            return {
                "matched": True,
                "answer": f"The Average Order Value (AOV) is **${avg:,.2f}** per transaction.",
                "data": pd.DataFrame({"Metric": ["Average Transaction Value"], "Value": [f"${avg:,.2f}"]})
            }
        return {"matched": True, "answer": "Sales column could not be identified or is not numeric.", "data": None}

    # 4. Highest transaction / Max sales
    if any(kw in q for kw in ["highest transaction", "largest sale", "max purchase", "biggest txn", "maximum sales"]):
        if total_col and pd.api.types.is_numeric_dtype(df[total_col]):
            max_idx = df[total_col].idxmax()
            row = df.loc[max_idx]
            details = f"The largest transaction is **${row[total_col]:,.2f}**."
            if txn_col:
                details += f" (Transaction ID: {row[txn_col]})"
            if cat_col:
                details += f" for a product in the **{row[cat_col]}** category."
            return {
                "matched": True,
                "answer": details,
                "data": pd.DataFrame([row])
            }
        return {"matched": True, "answer": "Total amount column not found.", "data": None}

    # 5. Top category
    if any(kw in q for kw in ["top category", "best selling category", "most popular category", "highest category"]):
        if cat_col and total_col and pd.api.types.is_numeric_dtype(df[total_col]):
            # Standardize categories
            df_temp = df.copy()
            df_temp[cat_col] = df_temp[cat_col].astype(str).str.strip().str.title()
            cat_sums = df_temp.groupby(cat_col)[total_col].sum().sort_values(ascending=False).reset_index()
            top_cat = cat_sums.iloc[0][cat_col]
            top_val = cat_sums.iloc[0][total_col]
            
            return {
                "matched": True,
                "answer": f"The top-selling category by revenue is **{top_cat}** with **${top_val:,.2f}** in sales.",
                "data": cat_sums
            }
        elif cat_col:
            cat_counts = df[cat_col].astype(str).str.strip().str.title().value_counts().reset_index()
            cat_counts.columns = [cat_col, "Transactions"]
            top_cat = cat_counts.iloc[0][cat_col]
            top_count = cat_counts.iloc[0]["Transactions"]
            return {
                "matched": True,
                "answer": f"The most popular category by transaction volume is **{top_cat}** with **{top_count}** purchases.",
                "data": cat_counts
            }
        return {"matched": True, "answer": "Category column not found.", "data": None}

    # 6. Average Age of customers
    if age_col and any(kw in q for kw in ["average age", "mean age", "how old"]):
        df_age = df[(df[age_col] >= 0) & (df[age_col] <= 110)] # filter valid ages
        if not df_age.empty:
            avg_age = df_age[age_col].mean()
            return {
                "matched": True,
                "answer": f"The average age of customers is **{avg_age:.1f} years** (excluding outliers).",
                "data": pd.DataFrame({"Metric": ["Average Customer Age"], "Value": [f"{avg_age:.1f} years"]})
            }
        return {"matched": True, "answer": "Age values not available.", "data": None}

    # 7. Gender split / transactions by gender
    if gender_col and any(kw in q for kw in ["gender split", "male vs female", "how many women", "how many men"]):
        df_gender = df.copy()
        df_gender[gender_col] = df_gender[gender_col].astype(str).str.strip().str.title().replace({'M': 'Male', 'F': 'Female'})
        g_counts = df_gender[gender_col].value_counts().reset_index()
        g_counts.columns = [gender_col, "Count"]
        g_counts["Percentage"] = (g_counts["Count"] / g_counts["Count"].sum() * 100).round(2).astype(str) + "%"
        
        answer_str = "Gender split of transactions:\n"
        for _, r in g_counts.iterrows():
            answer_str += f"- **{r[gender_col]}**: {r['Count']} transactions ({r['Percentage']})\n"
            
        return {
            "matched": True,
            "answer": answer_str,
            "data": g_counts
        }

    # 8. Missing values summary
    if any(kw in q for kw in ["missing", "null", "blanks", "empty columns"]):
        missing = df.isnull().sum().reset_index()
        missing.columns = ["Column", "Missing Count"]
        missing = missing[missing["Missing Count"] > 0]
        if len(missing) > 0:
            return {
                "matched": True,
                "answer": f"Found missing values in {len(missing)} column(s). See the list of missing fields below.",
                "data": missing
            }
        else:
            return {
                "matched": True,
                "answer": "Great news! There are **no missing values** in this dataset.",
                "data": None
            }

    # 9. Duplicates check
    if any(kw in q for kw in ["duplicate", "duplicated", "same rows"]):
        dups = df.duplicated().sum()
        if dups > 0:
            return {
                "matched": True,
                "answer": f"There are **{dups}** duplicate rows in the dataset.",
                "data": None
            }
        else:
            return {
                "matched": True,
                "answer": "No duplicate rows found.",
                "data": None
            }

    return {
        "matched": False,
        "answer": "I couldn't answer that query using my offline rules. Please try asking about 'total sales', 'top category', 'average spend', 'missing values', or 'gender split' — or enable LLM integration in the sidebar for custom analysis.",
        "data": None
    }

def query_llm(df: pd.DataFrame, question: str, provider: str, api_key: str) -> Dict[str, Any]:
    """
    LLM-powered query engine. Sends dataset schema and metadata, gets a python pandas query back,
    runs it locally, and generates the final response.
    """
    # 1. Gather schema metadata for the LLM prompt
    cols_desc = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        nulls = df[col].isnull().sum()
        unique = df[col].nunique()
        sample_vals = list(df[col].dropna().head(3).unique())
        cols_desc.append(f"- Column: '{col}' | Type: {dtype} | Missing: {nulls} | Unique: {unique} | Samples: {sample_vals}")
        
    cols_metadata = "\n".join(cols_desc)
    df_sample = df.head(5).to_markdown()
    
    prompt = f"""
You are an expert AI data analyst. You have access to a pandas DataFrame named `df`.
Here is the structure and metadata of the dataset:

Columns info:
{cols_metadata}

First 5 rows of df:
{df_sample}

User Question: "{question}"

You have two ways to answer:
1. Explain the answer directly in text if it is simple or you already know it from the summary.
2. If you need to filter or aggregate the dataframe to answer, write a short explanation AND write the exact Python pandas expression inside a markdown block with language tag `pandas`. The expression must return a pandas DataFrame or Series or single value (e.g. `df.groupby('Category')['Total'].mean()` or `df[df['Quantity'] < 0]`). Do NOT write assignment statements like `res = ...`, do NOT write `print()`, just write the single query expression that evaluates to the answer.

Format your response exactly as follows:
[Your natural language explanation of the answer, including figures if known]

```pandas
[Optional single line pandas expression to compute details]
```
"""

    answer_text = ""
    pandas_expr = None
    
    try:
        if provider == "Google Gemini":
            from google import genai
            from google.genai import types
            
            client = genai.Client(api_key=api_key)
            # Use gemini-2.5-flash as it is fast and excellent for coding / instruction-following
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            raw_text = response.text
        elif provider == "OpenAI":
            import openai
            
            client = openai.OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0
            )
            raw_text = response.choices[0].message.content
        else:
            return {"matched": False, "answer": f"Unknown LLM provider: {provider}", "data": None}
            
        # Parse the raw text for the pandas code block
        match = re.search(r'```pandas\s*(.*?)\s*```', raw_text, re.DOTALL)
        if match:
            pandas_expr = match.group(1).strip()
            # Remove any pandas expression from the answer text
            answer_text = raw_text.replace(match.group(0), "").strip()
        else:
            answer_text = raw_text.strip()
            
    except Exception as e:
        return {
            "matched": False,
            "answer": f"Error calling {provider} API: {str(e)}. Please check your API key and connection.",
            "data": None
        }

    # 2. Run the pandas expression if provided
    result_data = None
    if pandas_expr:
        try:
            # Create a safe namespace with df, np, pd
            allowed_globals = {
                'df': df,
                'pd': pd,
                'np': np
            }
            # Evaluate expression
            eval_res = eval(pandas_expr, allowed_globals)
            
            if isinstance(eval_res, pd.DataFrame):
                result_data = eval_res
            elif isinstance(eval_res, pd.Series):
                result_data = eval_res.reset_index()
            else:
                result_data = pd.DataFrame({"Result": [eval_res]})
                
            # If the LLM didn't give a detailed answer, summarize the evaluation
            if not answer_text:
                answer_text = f"Calculated result using expression: `{pandas_expr}`"
        except Exception as eval_err:
            answer_text += f"\n\n*(Note: AI attempted to run query `{pandas_expr}` but encountered error: {str(eval_err)})*"
            
    return {
        "matched": True,
        "answer": answer_text,
        "data": result_data,
        "code_run": pandas_expr
    }
