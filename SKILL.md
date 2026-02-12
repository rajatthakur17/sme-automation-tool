---
name: Indian GST and Financial Year Rules
description: Business rules and logic for handling Indian GST calculations and Financial Year determinations.
---

# Indian GST and Financial Year Business Rules

This document outlines the core business logic for the SME Automation Tool, specifically focusing on Indian Goods and Services Tax (GST) compliance and Financial Year (FY) calculations.

## 1. Financial Year (FY) Logic

In India, the Financial Year (FY) runs from **April 1st** of a given calendar year to **March 31st** of the following calendar year.

### Rules:
- **FY Notation**: FY 2023-24 denotes the period from April 1, 2023, to March 31, 2024.
- **Determination Logic**:
    - If Month is between **April (4)** and **December (12)**:
        - `FY Start Year` = `Calendar Year`
        - `FY End Year` = `Calendar Year + 1`
    - If Month is between **January (1)** and **March (3)**:
        - `FY Start Year` = `Calendar Year - 1`
        - `FY End Year` = `Calendar Year`

### Helper Function Logic (Python):
```python
def get_financial_year(date_obj):
    if date_obj.month >= 4:
        return f"{date_obj.year}-{str(date_obj.year + 1)[-2:]}"
    else:
        return f"{date_obj.year - 1}-{str(date_obj.year)[-2:]}"
```

## 2. GST Calculation Rules

GST calculation depends on the **Place of Supply (POS)** and the **Supplier's Location**.

### Core Concepts:
- **Intra-State Supply**: Supplier and Recipient are in the *same* state.
    - Tax applied: **CGST** (Central GST) + **SGST** (State GST).
    - Rate Split: Total GST Rate is split equally (e.g., 18% GST = 9% CGST + 9% SGST).
- **Inter-State Supply**: Supplier and Recipient are in *different* states.
    - Tax applied: **IGST** (Integrated GST).
    - Rate: Total GST Rate is applied as IGST (e.g., 18% GST = 18% IGST).

### GST Rate Slabs (Common):
- **0%**: Exempt goods/services.
- **5%**: Essential items.
- **12%**: Standard rate 1.
- **18%**: Standard rate 2 (Most services).
- **28%**: Luxury/Demerit goods.

### Calculation Formulas:

1.  **Taxable Value** (Base Amount) is known:
    - `GST Amount` = `Taxable Value` * (`GST Rate` / 100)
    - `Total Invoice Value` = `Taxable Value` + `GST Amount`

2.  **inclusive Amount** is known (Back-calculation):
    - `Taxable Value` = `Inclusive Amount` / (1 + (`GST Rate` / 100))
    - `GST Amount` = `inclusive Amount` - `Taxable Value`

### Validation Rules:
- **GSTIN Format**: 15 alphanumeric characters.
    - First 2 digits: State Code (e.g., 27 for Maharashtra, 07 for Delhi).
    - Next 10 chars: PAN of the entity.
    - 13th char: Entity code (number of registrations for the PAN).
    - 14th char: Default 'Z'.
    - 15th char: Checksum.

## 3. Date Formats
- Standard Business Date Format in India: `DD-MM-YYYY` or `DD/MM/YYYY`.
- System standard for storage: `YYYY-MM-DD` (ISO 8601).

## 4. Rounding Rules
- GST amounts should typically be rounded to the nearest Rupee or 2 decimal places as per specific accounting practices, but generally, total tax payable is rounded to the nearest Rupee.

---
**Usage**: Import this skill when implementing any module that processes dates or calculates tax liabilities to ensure compliance with Indian statutory norms.
