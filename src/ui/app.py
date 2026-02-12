
import streamlit as st
import pandas as pd
import sys
import os
import re
from datetime import datetime
from difflib import get_close_matches

# Add src to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from ingestion import ingestor, cleaner, validator
from reporting import reporting

# Page Configuration
st.set_page_config(
    page_title="SME Automation Tool",
    page_icon="📊",
    layout="wide"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .step-header {
        font-size: 1.8rem;
        font-weight: 600;
        color: #2c3e50;
        margin-top: 2rem;
        padding: 1rem;
        background: linear-gradient(90deg, #e8f4f8 0%, #ffffff 100%);
        border-left: 4px solid #1f77b4;
    }
    .health-score-excellent {
        font-size: 3rem;
        font-weight: bold;
        color: #28a745;
    }
    .health-score-good {
        font-size: 3rem;
        font-weight: bold;
        color: #ffc107;
    }
    .health-score-fair {
        font-size: 3rem;
        font-weight: bold;
        color: #fd7e14;
    }
    .health-score-poor {
        font-size: 3rem;
        font-weight: bold;
        color: #dc3545;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #dee2e6;
    }
</style>
""", unsafe_allow_html=True)

# Helper Functions

def smart_column_mapper(df, required_patterns=None):
    """
    Intelligent column mapping using fuzzy matching and pattern recognition.
    Returns: (mapping_dict, warnings_list, original_columns)
    """
    if required_patterns is None:
        required_patterns = {
            'gstin': ['gstin', 'gst_no', 'gst_number', 'gst_id', 'tax_id', 'tin'],
            'date': ['date', 'invoice_date', 'inv_date', 'txn_date', 'transaction_date', 'bill_date'],
            'amount': ['amount', 'total', 'value', 'invoice_value', 'total_amount', 'bill_amount'],
            'customer': ['customer', 'party_name', 'buyer', 'customer_name', 'client']
        }
    
    mapping = {}
    warnings = []
    original_columns = list(df.columns)
    
    # Normalize column names for matching
    normalized_cols = {col: col.strip().lower().replace(' ', '_') for col in df.columns}
    
    for target_name, patterns in required_patterns.items():
        found = False
        for col, normalized in normalized_cols.items():
            if normalized in patterns or any(pattern in normalized for pattern in patterns):
                mapping[col] = target_name
                found = True
                break
        
        # Try fuzzy matching if exact match not found
        if not found:
            matches = get_close_matches(target_name, normalized_cols.values(), n=1, cutoff=0.6)
            if matches:
                # Find original column name
                for col, normalized in normalized_cols.items():
                    if normalized == matches[0]:
                        mapping[col] = target_name
                        found = True
                        break
        
        if not found and target_name in ['gstin', 'date', 'amount']:
            warnings.append(f"⚠️ Required column '{target_name.upper()}' not found. Please ensure your data includes this field.")
    
    return mapping, warnings, original_columns


def calculate_health_score(df, required_columns=None):
    """
    Calculate data quality health score (0-100) with detailed breakdown.
    Returns: (score, breakdown_dict)
    """
    if required_columns is None:
        required_columns = ['date', 'amount']
    
    breakdown = {}
    total_score = 0
    
    # 1. Column Completeness (40 points)
    columns_present = sum(1 for col in required_columns if col in df.columns)
    columns_score = (columns_present / len(required_columns)) * 40 if required_columns else 40
    breakdown['Column Completeness'] = f"{columns_score:.0f}/40"
    total_score += columns_score
    
    # 2. Data Completeness (30 points)
    if len(df) > 0:
        non_null_ratio = df.notna().sum().sum() / (len(df) * len(df.columns))
        completeness_score = non_null_ratio * 30
        breakdown['Data Completeness'] = f"{completeness_score:.0f}/30 ({non_null_ratio*100:.1f}% filled)"
        total_score += completeness_score
    else:
        breakdown['Data Completeness'] = "0/30 (No data)"
    
    # 3. Format Validity (20 points)
    format_score = 0
    format_issues = []
    
    # Check date formats
    date_cols = [col for col in df.columns if 'date' in col.lower()]
    if date_cols:
        for col in date_cols:
            try:
                pd.to_datetime(df[col], errors='coerce')
                format_score += 10
            except:
                format_issues.append(f"Date format in '{col}'")
    else:
        format_score += 10  # No date columns, give benefit of doubt
    
    # Check GSTIN format if present
    gstin_cols = [col for col in df.columns if 'gstin' in col.lower() or 'gst' in col.lower()]
    if gstin_cols:
        gstin_col = gstin_cols[0]
        valid_gstin = df[gstin_col].astype(str).str.match(r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$').sum()
        if len(df) > 0:
            format_score += (valid_gstin / len(df)) * 10
    else:
        format_score += 10  # No GSTIN column, give benefit of doubt
    
    breakdown['Format Validity'] = f"{format_score:.0f}/20"
    total_score += format_score
    
    # 4. Duplicate Detection (10 points)
    duplicate_ratio = 1 - (df.duplicated().sum() / len(df)) if len(df) > 0 else 1
    duplicate_score = duplicate_ratio * 10
    breakdown['No Duplicates'] = f"{duplicate_score:.0f}/10 ({duplicate_ratio*100:.1f}% unique)"
    total_score += duplicate_score
    
    return round(total_score, 1), breakdown


def get_health_score_color(score):
    """Return color class based on health score."""
    if score >= 90:
        return 'health-score-excellent'
    elif score >= 70:
        return 'health-score-good'
    elif score >= 50:
        return 'health-score-fair'
    else:
        return 'health-score-poor'


def get_health_score_label(score):
    """Return label based on health score."""
    if score >= 90:
        return 'Excellent ✅'
    elif score >= 70:
        return 'Good ✓'
    elif score >= 50:
        return 'Fair ⚠️'
    else:
        return 'Poor ❌'


# Main Application
st.markdown('<h1 class="main-header">📊 SME Automation Tool</h1>', unsafe_allow_html=True)
st.markdown("**Professional Excel Intelligence Engine for Indian SMEs**")
st.markdown("---")

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'uploaded_file_data' not in st.session_state:
    st.session_state.uploaded_file_data = None

# Progress indicator
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Step 1", "Upload", delta="📁" if st.session_state.step >= 1 else "")
with col2:
    st.metric("Step 2", "Map & Clean", delta="🔄" if st.session_state.step >= 2 else "")
with col3:
    st.metric("Step 3", "Results", delta="✅" if st.session_state.step >= 3 else "")

st.markdown("---")

# STEP 1: Upload
st.markdown('<div class="step-header">Step 1: Upload Your Data 📁</div>', unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Drag and drop your file here or click to browse",
    type=['csv', 'xlsx', 'xls'],
    help="Supported formats: CSV, Excel (.xlsx, .xls)"
)

if uploaded_file is not None:
    # Display file information
    col1, col2, col3 = st.columns(3)
    
    file_ext = os.path.splitext(uploaded_file.name)[1].lower()
    file_type = "CSV File 📄" if file_ext == '.csv' else "Excel File 📊"
    file_size = f"{uploaded_file.size / 1024:.1f} KB"
    
    with col1:
        st.info(f"**File Name:** {uploaded_file.name}")
    with col2:
        st.info(f"**File Type:** {file_type}")
    with col3:
        st.info(f"**File Size:** {file_size}")
    
    # Save file temporarily
    temp_filename = f"temp_ingest_{uploaded_file.name}"
    with open(temp_filename, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    try:
        # Load file
        with st.spinner("Loading file..."):
            df = ingestor.load_file(temp_filename)
            st.session_state.uploaded_file_data = df
            st.session_state.temp_filename = temp_filename
            if st.session_state.step < 2:
                st.session_state.step = 2
        
        st.success(f"✅ File loaded successfully! {len(df)} rows detected.")
        
        # Preview
        with st.expander("📋 Preview Raw Data (First 5 rows)"):
            st.dataframe(df.head(), use_container_width=True)
        
        # STEP 2: Map & Clean
        st.markdown('<div class="step-header">Step 2: Map & Clean Data 🔄</div>', unsafe_allow_html=True)
        
        with st.status("Analyzing Data Patterns...", expanded=True) as status:
            st.write("🔍 Detecting columns...")
            
            # Smart column mapping
            mapping, warnings, original_cols = smart_column_mapper(df)
            
            st.write("🧹 Applying standardization...")
            cleaned_df = cleaner.standardize_columns(df)
            
            # Apply mapping
            if mapping:
                cleaned_df = cleaned_df.rename(columns={k: mapping[k] for k in mapping.keys()})
            
            st.session_state.cleaned_df = cleaned_df
            st.session_state.mapping = mapping
            st.session_state.warnings = warnings
            
            status.update(label="✅ Analysis Complete!", state="complete")
        
        # Display mapping results
        if mapping:
            st.success(f"🎯 Auto-mapped {len(mapping)} columns")
            
            mapping_df = pd.DataFrame([
                {"Original Column": orig, "→": "→", "Mapped To": mapped}
                for orig, mapped in mapping.items()
            ])
            st.dataframe(mapping_df, use_container_width=True, hide_index=True)
        else:
            st.info("ℹ️ No automatic column mapping applied. Using original column names.")
        
        # Display warnings
        if warnings:
            st.warning("**Data Quality Warnings:**")
            for warning in warnings:
                st.markdown(f"- {warning}")
        
        # Preview cleaned data
        with st.expander("📊 Preview Cleaned Data (First 5 rows)"):
            st.dataframe(cleaned_df.head(), use_container_width=True)
        
        # STEP 3: Results
        st.markdown('<div class="step-header">Step 3: Results & Download 📈</div>', unsafe_allow_html=True)
        
        # Calculate health score
        required_cols = ['date', 'amount']
        health_score, breakdown = calculate_health_score(cleaned_df, required_cols)
        
        score_color = get_health_score_color(health_score)
        score_label = get_health_score_label(health_score)
        
        # Display health score prominently
        st.markdown("### Data Health Score")
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown(f'<div class="{score_color}">{health_score}</div>', unsafe_allow_html=True)
            st.markdown(f"**{score_label}**")
        
        with col2:
            st.markdown("**Score Breakdown:**")
            for metric, value in breakdown.items():
                st.text(f"• {metric}: {value}")
        
        st.markdown("---")
        
        # Data quality metrics
        st.markdown("### 📊 Data Quality Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Rows", len(cleaned_df))
        
        with col2:
            missing_values = cleaned_df.isna().sum().sum()
            st.metric("Missing Values", missing_values)
        
        with col3:
            duplicates = cleaned_df.duplicated().sum()
            st.metric("Duplicate Records", duplicates)
        
        with col4:
            completeness = (1 - missing_values / (len(cleaned_df) * len(cleaned_df.columns))) * 100
            st.metric("Completeness", f"{completeness:.1f}%")
        
        st.markdown("---")
        
        # Generate Report
        st.markdown("### 📄 Professional Report")
        
        if st.button("📊 Download Professional Report", type="primary", use_container_width=True):
            with st.status("Generating professional report...", expanded=True) as status:
                st.write("📝 Creating Dashboard...")
                st.write("📋 Formatting Cleaned Data...")
                st.write("⚠️ Compiling Error Log...")
                
                # Prepare error dataframe
                error_df = None
                if warnings:
                    error_data = []
                    for warning in warnings:
                        error_data.append({
                            'error_reason': warning,
                            'details': 'Column mapping issue'
                        })
                    if error_data:
                        error_df = pd.DataFrame(error_data)
                
                # Generate report
                report_filename = "sme_professional_report.xlsx"
                reporting.generate_report(
                    cleaned_df=cleaned_df,
                    error_df=error_df,
                    output_path=report_filename
                )
                
                status.update(label="✅ Report Generated!", state="complete")
            
            st.success("🎉 Professional report generated successfully!")
            
            # Download button
            with open(report_filename, "rb") as file:
                st.download_button(
                    label="⬇️ Download Excel Report",
                    data=file,
                    file_name=report_filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    use_container_width=True
                )
        
        if st.session_state.step < 3:
            st.session_state.step = 3
        
    except Exception as e:
        st.error(f"❌ Error processing file: {e}")
        st.exception(e)
    
    finally:
        # Cleanup handled by user session end
        pass

else:
    st.info("👆 Please upload a CSV or Excel file to get started")

# Footer
st.markdown("---")
st.markdown("**SME Automation Tool** | Built for Indian SMEs | Powered by AI")
