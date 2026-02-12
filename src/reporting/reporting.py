
import pandas as pd
import xlsxwriter
from typing import Optional
from datetime import datetime


def generate_report(
    cleaned_df: pd.DataFrame,
    error_df: Optional[pd.DataFrame] = None,
    output_path: str = "report.xlsx"
) -> str:
    """
    Generate a multi-sheet Excel workbook with Dashboard, Cleaned Data, and Error Log.
    
    Args:
        cleaned_df: DataFrame with cleaned/standardized data
        error_df: Optional DataFrame with validation errors (includes 'error_reason' column)
        output_path: Path where the Excel file will be saved
        
    Returns:
        Path to the generated Excel file
    """
    # Create workbook
    workbook = xlsxwriter.Workbook(output_path)
    
    # Define formats
    bold_format = workbook.add_format({'bold': True, 'font_size': 12})
    header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#4472C4',
        'font_color': 'white',
        'border': 1
    })
    kpi_label_format = workbook.add_format({
        'bold': True,
        'font_size': 14,
        'align': 'left'
    })
    kpi_value_format = workbook.add_format({
        'bold': True,
        'font_size': 18,
        'align': 'left',
        'num_format': '#,##0.00'
    })
    error_format = workbook.add_format({'font_color': 'red'})
    
    # Sheet 1: Dashboard
    _create_dashboard_sheet(workbook, cleaned_df, error_df, kpi_label_format, kpi_value_format)
    
    # Sheet 2: Cleaned Data
    _create_cleaned_data_sheet(workbook, cleaned_df, header_format)
    
    # Sheet 3: Error Log (if errors exist)
    if error_df is not None and not error_df.empty:
        _create_error_log_sheet(workbook, error_df, header_format, error_format)
    
    workbook.close()
    return output_path


def _create_dashboard_sheet(workbook, cleaned_df, error_df, kpi_label_format, kpi_value_format):
    """Create Dashboard sheet with KPIs and charts."""
    dashboard = workbook.add_worksheet('Dashboard')
    
    # Calculate KPIs
    total_sales = 0
    total_gst = 0
    
    # Look for amount/sales columns
    amount_cols = [col for col in cleaned_df.columns if any(
        term in col.lower() for term in ['amount', 'sales', 'total', 'value', 'revenue']
    )]
    if amount_cols:
        # Use the first matching column
        total_sales = cleaned_df[amount_cols[0]].sum() if pd.api.types.is_numeric_dtype(cleaned_df[amount_cols[0]]) else 0
    
    # Look for GST columns
    gst_cols = [col for col in cleaned_df.columns if 'gst' in col.lower()]
    if gst_cols:
        total_gst = cleaned_df[gst_cols[0]].sum() if pd.api.types.is_numeric_dtype(cleaned_df[gst_cols[0]]) else 0
    
    total_errors = len(error_df) if error_df is not None else 0
    
    # Write KPIs
    dashboard.write('A1', 'Executive Summary', kpi_label_format)
    dashboard.write('A3', 'Total Sales:', kpi_label_format)
    dashboard.write('B3', total_sales, kpi_value_format)
    dashboard.write('A4', 'Total GST:', kpi_label_format)
    dashboard.write('B4', total_gst, kpi_value_format)
    dashboard.write('A5', 'Total Errors:', kpi_label_format)
    dashboard.write('B5', total_errors, kpi_value_format)
    
    # Create Top Products chart
    _create_top_products_chart(dashboard, cleaned_df, workbook)
    
    # Set column widths
    dashboard.set_column('A:A', 20)
    dashboard.set_column('B:B', 20)


def _create_top_products_chart(worksheet, cleaned_df, workbook):
    """Create a bar chart showing top products by sales."""
    # Find product and amount columns
    product_cols = [col for col in cleaned_df.columns if any(
        term in col.lower() for term in ['product', 'item', 'name', 'customer']
    )]
    amount_cols = [col for col in cleaned_df.columns if any(
        term in col.lower() for term in ['amount', 'sales', 'total', 'value', 'revenue']
    )]
    
    if not product_cols or not amount_cols:
        worksheet.write('A7', 'Top Products chart unavailable (no product/amount columns found)')
        return
    
    product_col = product_cols[0]
    amount_col = amount_cols[0]
    
    # Aggregate by product
    try:
        top_products = cleaned_df.groupby(product_col)[amount_col].sum().sort_values(ascending=False).head(10)
        
        # Write chart data starting at row 7
        worksheet.write('D7', 'Top Products', workbook.add_format({'bold': True, 'font_size': 12}))
        worksheet.write('D8', 'Product', workbook.add_format({'bold': True}))
        worksheet.write('E8', 'Sales', workbook.add_format({'bold': True}))
        
        for i, (product, sales) in enumerate(top_products.items()):
            worksheet.write(8 + i, 3, str(product))  # Column D
            worksheet.write(8 + i, 4, sales)  # Column E
        
        # Create chart
        chart = workbook.add_chart({'type': 'bar'})
        chart.add_series({
            'name': 'Sales',
            'categories': f'=Dashboard!$D$9:$D${8 + len(top_products)}',
            'values': f'=Dashboard!$E$9:$E${8 + len(top_products)}',
            'gap': 150,
        })
        chart.set_title({'name': 'Top Products by Sales'})
        chart.set_x_axis({'name': 'Sales Amount'})
        chart.set_y_axis({'name': 'Products'})
        chart.set_legend({'position': 'none'})
        
        # Insert chart
        worksheet.insert_chart('D' + str(9 + len(top_products) + 2), chart, {
            'x_scale': 1.5,
            'y_scale': 1.5
        })
        
    except Exception as e:
        worksheet.write('D7', f'Top Products chart unavailable: {str(e)}')


def _create_cleaned_data_sheet(workbook, cleaned_df, header_format):
    """Create Cleaned Data sheet with frozen headers and auto-width columns."""
    cleaned_sheet = workbook.add_worksheet('Cleaned Data')
    
    # Write headers
    for col_num, column_name in enumerate(cleaned_df.columns):
        cleaned_sheet.write(0, col_num, column_name, header_format)
    
    # Write data
    for row_num, row_data in enumerate(cleaned_df.values, start=1):
        for col_num, cell_value in enumerate(row_data):
            # Handle different data types
            if pd.isna(cell_value):
                cleaned_sheet.write(row_num, col_num, '')
            elif isinstance(cell_value, (int, float)):
                cleaned_sheet.write(row_num, col_num, cell_value)
            else:
                cleaned_sheet.write(row_num, col_num, str(cell_value))
    
    # Freeze top row
    cleaned_sheet.freeze_panes(1, 0)
    
    # Auto-adjust column widths
    for col_num, column_name in enumerate(cleaned_df.columns):
        # Calculate max width needed
        max_width = len(str(column_name))
        for row_data in cleaned_df[column_name].astype(str):
            max_width = max(max_width, len(str(row_data)))
        # Set width (max 50 to avoid extremely wide columns)
        cleaned_sheet.set_column(col_num, col_num, min(max_width + 2, 50))


def _create_error_log_sheet(workbook, error_df, header_format, error_format):
    """Create Error Log sheet with validation failures highlighted in red."""
    error_sheet = workbook.add_worksheet('Error Log')
    
    # Write headers
    for col_num, column_name in enumerate(error_df.columns):
        error_sheet.write(0, col_num, column_name, header_format)
    
    # Write error data with red formatting
    for row_num, row_data in enumerate(error_df.values, start=1):
        for col_num, cell_value in enumerate(row_data):
            # Use error format (red text) for all cells in error rows
            if pd.isna(cell_value):
                error_sheet.write(row_num, col_num, '', error_format)
            elif isinstance(cell_value, (int, float)):
                error_sheet.write(row_num, col_num, cell_value, error_format)
            else:
                error_sheet.write(row_num, col_num, str(cell_value), error_format)
    
    # Auto-adjust column widths
    for col_num, column_name in enumerate(error_df.columns):
        max_width = len(str(column_name))
        for row_data in error_df[column_name].astype(str):
            max_width = max(max_width, len(str(row_data)))
        error_sheet.set_column(col_num, col_num, min(max_width + 2, 50))
    
    # Freeze top row
    error_sheet.freeze_panes(1, 0)
