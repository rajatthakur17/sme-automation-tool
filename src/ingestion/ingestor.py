
import pandas as pd
import os

def load_file(filepath: str) -> pd.DataFrame:
    """
    Loads a file into a pandas DataFrame.
    Supports .csv, .xlsx, .xls.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    ext = os.path.splitext(filepath)[1].lower()

    if ext == '.csv':
        return pd.read_csv(filepath)
    elif ext in ['.xlsx', '.xls']:
        return pd.read_excel(filepath)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")
