# SME Automation Tool

**Professional Excel Intelligence Engine for Indian SMEs**

A powerful automation tool designed to streamline data processing, validation, and reporting for small and medium enterprises in India. The tool provides intelligent column mapping, data quality scoring, and professional Excel report generation with GST compliance.

## Features

### 🚀 3-Step Workflow
- **Step 1: Upload** - Drag-and-drop file uploader supporting CSV and Excel files
- **Step 2: Map & Clean** - Smart auto-mapping with fuzzy column detection
- **Step 3: Results** - Data Health Score (0-100) with professional report generation

### 📊 Smart Column Mapping
- Automatic detection of common business columns (GSTIN, Date, Amount, Customer)
- Fuzzy matching for flexible column names
- Warning system for missing required fields

### 📈 Data Health Score
Comprehensive data quality scoring based on:
- **Column Completeness** (40 points)
- **Data Completeness** (30 points) 
- **Format Validity** (20 points)
- **No Duplicates** (10 points)

### 📄 Professional Excel Reports
Multi-sheet workbooks with:
- **Dashboard**: Executive summary with KPIs and Top Products chart
- **Cleaned Data**: Frozen headers and auto-adjusted columns
- **Error Log**: Red-highlighted validation errors

### 🇮🇳 Indian Business Compliance
- GSTIN format validation (15-character alphanumeric)
- Financial Year (FY) calculations (April-March)
- GST tax computation (Intra/Inter-state)

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd sme_automation_tool
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the Streamlit application:
```bash
python -m streamlit run src/ui/app.py
```

Or use the batch file (Windows):
```bash
run.bat
```

The application will open in your default browser at `http://localhost:8501`

## Project Structure

```
sme_automation_tool/
├── src/
│   ├── ingestion/      # Data loading and validation
│   ├── reporting/      # Excel report generation
│   └── ui/            # Streamlit web interface
├── data/              # Sample data files
├── tests/             # Unit tests
├── requirements.txt   # Python dependencies
├── SKILL.md          # Indian GST and FY business rules
└── README.md         # This file
```

## Requirements

- Python 3.8+
- pandas
- numpy
- openpyxl
- xlsxwriter
- streamlit

See `requirements.txt` for complete list.

## Business Rules

The tool follows Indian GST and Financial Year regulations. See [SKILL.md](SKILL.md) for detailed business rules including:
- GSTIN validation format
- GST calculation formulas (CGST/SGST/IGST)
- Financial Year determination logic
- Date format standards

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues or questions, please open an issue on GitHub.

---

**Built for Indian SMEs | Powered by AI**
