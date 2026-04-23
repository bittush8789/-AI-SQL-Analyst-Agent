import os
import pandas as pd
from slugify import slugify
from datetime import datetime

def save_to_csv(df, filename_prefix="export"):
    if not os.path.exists('exports'):
        os.makedirs('exports')
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"exports/{slugify(filename_prefix)}_{timestamp}.csv"
    df.to_csv(filename, index=False)
    return filename

def save_to_excel(df, filename_prefix="export"):
    if not os.path.exists('exports'):
        os.makedirs('exports')
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"exports/{slugify(filename_prefix)}_{timestamp}.xlsx"
    df.to_excel(filename, index=False)
    return filename

def format_currency(value):
    return f"₹{value:,.2f}"

def format_number(value):
    return f"{value:,}"
