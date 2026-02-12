
import pandas as pd

def validate_schema(df: pd.DataFrame, required_columns: list) -> bool:
    """
    Checks if all required columns are present in the DataFrame.
    Raises ValueError if any are missing.
    Returns True if successful.
    """
    missing = [col for col in required_columns if col not in df.columns]
    
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
        
    return True
