
import pandas as pd
import re

def standardize_columns(df: pd.DataFrame, mapping: dict = None) -> pd.DataFrame:
    """
    Standardizes column names:
    - Strips whitespace
    - Converts to lowercase
    - Replaces spaces with underscores
    - Renames columns based on mapping if provided
    """
    df = df.copy()
    
    # Basic cleaning
    df.columns = df.columns.astype(str).str.strip().str.lower().str.replace(r'\s+', '_', regex=True)
    
    # Rename based on mapping if provided
    if mapping:
        # The mapping keys should be in the standardized format (lowercase, underscore)
        # to ensure they match the cleaned columns. 
        # Or, we can assume mapping keys are as per user's expected input.
        # Let's assume mapping keys match the *cleaned* column names for now, 
        # or we could attempt to map before cleaning. 
        # A safer bet for this utility is to just rename what matches.
        df.rename(columns=mapping, inplace=True)
        
    return df

def clean_dates(df: pd.DataFrame, date_cols: list) -> pd.DataFrame:
    """
    Converts specified columns to datetime objects.
    """
    df = df.copy()
    for col in date_cols:
        if col in df.columns:
            # coerce errors will turn unparseable data into NaT
            df[col] = pd.to_datetime(df[col], errors='coerce')
    return df
