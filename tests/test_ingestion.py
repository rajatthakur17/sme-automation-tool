
import pytest
import pandas as pd
import sys
import os
from unittest.mock import patch, MagicMock

# Add src to sys.path to ensure modules can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from ingestion import ingestor, cleaner, validator

# --- Ingestor Tests ---
def test_load_file_csv():
    with patch('pandas.read_csv') as mock_read_csv, \
         patch('os.path.exists', return_value=True):
        mock_read_csv.return_value = pd.DataFrame({'a': [1], 'b': [2]})
        df = ingestor.load_file('dummy.csv')
        mock_read_csv.assert_called_once_with('dummy.csv')
        assert not df.empty

def test_load_file_not_found():
    with pytest.raises(FileNotFoundError):
        ingestor.load_file('non_existent_file.csv')

def test_load_file_unsupported_extension():
    # We need to mock os.path.exists to return True for this test to reach extension check
    with patch('os.path.exists', return_value=True):
        with pytest.raises(ValueError, match="Unsupported file extension"):
            ingestor.load_file('dummy.txt')

# --- Cleaner Tests ---
def test_standardize_columns():
    df = pd.DataFrame({'  Column A  ': [1], 'Column B': [2], 'camelCase': [3]})
    
    # Test basic cleaning
    cleaned_df = cleaner.standardize_columns(df)
    assert 'column_a' in cleaned_df.columns
    assert 'column_b' in cleaned_df.columns
    assert 'camelcase' in cleaned_df.columns
    
    # Test mapping
    mapping = {'column_a': 'new_col_a'}
    mapped_df = cleaner.standardize_columns(df, mapping=mapping)
    assert 'new_col_a' in mapped_df.columns

def test_clean_dates():
    df = pd.DataFrame({'date_col': ['2023-01-01', 'invalid_date', '01/02/2023']})
    cleaned_df = cleaner.clean_dates(df, ['date_col'])
    
    assert pd.api.types.is_datetime64_any_dtype(cleaned_df['date_col'])
    assert not pd.isna(cleaned_df['date_col'][0])
    assert pd.isna(cleaned_df['date_col'][1]) # invalid_date should be NaT

# --- Validator Tests ---
def test_validate_schema_success():
    df = pd.DataFrame({'col1': [1], 'col2': [2]})
    assert validator.validate_schema(df, ['col1', 'col2']) is True

def test_validate_schema_missing_col():
    df = pd.DataFrame({'col1': [1]})
    with pytest.raises(ValueError, match="Missing required columns"):
        validator.validate_schema(df, ['col1', 'col2'])
