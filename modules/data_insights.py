import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import re
from typing import Dict, Any, Tuple

def get_summary_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Computes key performance indicator metrics from the dataframe.
    """
    metrics = {}
    
    # 1. Total Rows
    metrics["total_records"] = len(df)
    
    # Find columns
    total_col = next((c for c in df.columns if re.search(r'\b(total|amount|total_amount|totalamount)\b', c, re.IGNORECASE)), None)
    qty_col = next((c for c in df.columns if re.search(r'\b(qty|quantity)\b', c, re.IGNORECASE)), None)
    cat_col = next((c for c in df.columns if re.search(r'\b(category|product_category|dept|department)\b', c, re.IGNORECASE)), None)
    date_col = next((c for c in df.columns if re.search(r'\b(date|time|timestamp)\b', c, re.IGNORECASE)), None)
    
    # Clean temporary df for numeric operations (remove negative/NaN for basic KPI display)
    df_clean = df.copy()
    if total_col and pd.api.types.is_numeric_dtype(df_clean[total_col]):
        df_clean[total_col] = df_clean[total_col].fillna(0)
        # For KPI, show positive totals primarily, or absolute values
        total_revenue = df_clean[df_clean[total_col] > 0][total_col].sum()
        metrics["total_revenue"] = float(total_revenue)
        metrics["aov"] = float(df_clean[df_clean[total_col] > 0][total_col].mean()) if len(df_clean[df_clean[total_col] > 0]) > 0 else 0.0
    else:
        metrics["total_revenue"] = None
        metrics["aov"] = None

    if qty_col and pd.api.types.is_numeric_dtype(df_clean[qty_col]):
        df_clean[qty_col] = df_clean[qty_col].fillna(0)
        total_qty = df_clean[df_clean[qty_col] > 0][qty_col].sum()
        metrics["total_quantity"] = int(total_qty)
    else:
        metrics["total_quantity"] = None

    if cat_col and total_col and pd.api.types.is_numeric_dtype(df_clean[total_col]):
        # Group by category, strip whitespace and standardize for this chart
        df_clean[cat_col] = df_clean[cat_col].astype(str).str.strip().str.title()
        cat_sums = df_clean.groupby(cat_col)[total_col].sum()
        if not cat_sums.empty:
            top_cat = cat_sums.idxmax()
            top_val = cat_sums.max()
            metrics["top_category"] = f"{top_cat} (${top_val:,.2f})"
        else:
            metrics["top_category"] = "N/A"
    elif cat_col:
        top_cat = df_clean[cat_col].astype(str).str.strip().str.title().mode()
        metrics["top_category"] = top_cat.iloc[0] if not top_cat.empty else "N/A"
    else:
        metrics["top_category"] = "N/A"

    return metrics

def generate_charts(df: pd.DataFrame) -> Dict[str, go.Figure]:
    """
    Auto-detects columns and generates relevant interactive Plotly charts.
    """
    charts = {}
    
    # Standardize column mappings
    date_col = next((c for c in df.columns if re.search(r'\b(date|time|timestamp)\b', c, re.IGNORECASE)), None)
    cat_col = next((c for c in df.columns if re.search(r'\b(category|product_category|dept|department)\b', c, re.IGNORECASE)), None)
    total_col = next((c for c in df.columns if re.search(r'\b(total|amount|total_amount|totalamount)\b', c, re.IGNORECASE)), None)
    age_col = next((c for c in df.columns if re.search(r'\b(age)\b', c, re.IGNORECASE)), None)
    gender_col = next((c for c in df.columns if re.search(r'\b(gender|sex)\b', c, re.IGNORECASE)), None)
    
    df_clean = df.copy()
    
    # 1. Sales Over Time (Trend)
    if date_col and total_col and pd.api.types.is_numeric_dtype(df_clean[total_col]):
        df_trend = df_clean.copy()
        # Filter invalid dates
        df_trend[date_col] = pd.to_datetime(df_trend[date_col], errors='coerce')
        df_trend = df_trend.dropna(subset=[date_col])
        
        # Strip future dates (> 2028 or similar if current is 2026)
        df_trend = df_trend[df_trend[date_col] <= pd.Timestamp('2028-01-01')]
        
        # Group by day
        df_trend['Day'] = df_trend[date_col].dt.date
        daily_sales = df_trend.groupby('Day')[total_col].sum().reset_index()
        daily_sales = daily_sales.sort_values('Day')
        
        fig = px.line(
            daily_sales, 
            x='Day', 
            y=total_col,
            labels={'Day': 'Date', total_col: 'Total Sales ($)'},
            title='Daily Sales Revenue Trend',
            template='plotly_white'
        )
        fig.update_traces(line=dict(color='#3B82F6', width=3), hovertemplate='Date: %{x}<br>Revenue: $%{y:,.2f}')
        fig.update_layout(
            hovermode='x unified',
            font=dict(family="Inter, sans-serif"),
            title_font=dict(size=16, color='#1E293B', weight='bold'),
            margin=dict(l=40, r=40, t=50, b=40)
        )
        charts["sales_trend"] = fig

    # 2. Revenue By Product Category (Bar Chart)
    if cat_col:
        df_bar = df_clean.copy()
        df_bar[cat_col] = df_bar[cat_col].astype(str).str.strip().str.title()
        
        if total_col and pd.api.types.is_numeric_dtype(df_bar[total_col]):
            cat_data = df_bar.groupby(cat_col)[total_col].sum().reset_index()
            y_label = 'Total Revenue ($)'
            y_col = total_col
            title = 'Revenue by Product Category'
            hover_fmt = '$%{y:,.2f}'
        else:
            cat_data = df_bar.groupby(cat_col).size().reset_index(name='Transactions')
            y_label = 'Transaction Count'
            y_col = 'Transactions'
            title = 'Transactions by Category'
            hover_fmt = '%{y:,}'
            
        cat_data = cat_data.sort_values(y_col, ascending=False)
        
        fig = px.bar(
            cat_data,
            x=cat_col,
            y=y_col,
            labels={cat_col: 'Category', y_col: y_label},
            title=title,
            template='plotly_white',
            color=y_col,
            color_continuous_scale=px.colors.sequential.Blues
        )
        fig.update_traces(hovertemplate='Category: %{x}<br>Value: ' + hover_fmt)
        fig.update_layout(
            showlegend=False,
            coloraxis_showscale=False,
            font=dict(family="Inter, sans-serif"),
            title_font=dict(size=16, color='#1E293B', weight='bold'),
            margin=dict(l=40, r=40, t=50, b=40)
        )
        charts["category_revenue"] = fig

    # 3. Demographics: Age distribution (Histogram / Bar)
    if age_col and pd.api.types.is_numeric_dtype(df_clean[age_col]):
        df_age = df_clean.copy()
        # Clean extreme outliers for this chart to avoid skewed axes
        df_age = df_age[(df_age[age_col] >= 0) & (df_age[age_col] <= 100)]
        
        # Categorize ages into brackets
        bins = [0, 25, 35, 45, 55, 65, 120]
        labels = ['18-25', '26-35', '36-45', '46-55', '56-65', '66+']
        df_age['Age Bracket'] = pd.cut(df_age[age_col], bins=bins, labels=labels, right=True)
        
        age_dist = df_age.groupby('Age Bracket', observed=False).size().reset_index(name='Customers')
        
        fig = px.bar(
            age_dist,
            x='Age Bracket',
            y='Customers',
            title='Customer Distribution by Age Bracket',
            labels={'Age Bracket': 'Age Group', 'Customers': 'Number of Transactions'},
            template='plotly_white'
        )
        fig.update_traces(marker_color='#10B981', hovertemplate='Age Group: %{x}<br>Transactions: %{y}')
        fig.update_layout(
            font=dict(family="Inter, sans-serif"),
            title_font=dict(size=16, color='#1E293B', weight='bold'),
            margin=dict(l=40, r=40, t=50, b=40)
        )
        charts["age_distribution"] = fig

    # 4. Demographics: Gender split (Pie Chart)
    if gender_col:
        df_gender = df_clean.copy()
        # Standardize gender names
        df_gender[gender_col] = df_gender[gender_col].astype(str).str.strip().str.title()
        # Mapping simple M/F or long Male/Female
        df_gender[gender_col] = df_gender[gender_col].replace({'M': 'Male', 'F': 'Female'})
        
        gender_data = df_gender.groupby(gender_col).size().reset_index(name='Count')
        
        fig = px.pie(
            gender_data,
            values='Count',
            names=gender_col,
            title='Transaction Share by Gender',
            color_discrete_sequence=['#F43F5E', '#06B6D4', '#94A3B8'],
            hole=0.4
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(
            font=dict(family="Inter, sans-serif"),
            title_font=dict(size=16, color='#1E293B', weight='bold'),
            margin=dict(l=40, r=40, t=50, b=40)
        )
        charts["gender_split"] = fig
        
    return charts
