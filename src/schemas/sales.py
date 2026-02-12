from pydantic import BaseModel, Field
from datetime import date
from typing import Optional
from .common import GSTIN

class SalesRecord(BaseModel):
    invoice_id: str = Field(..., alias="Invoice ID")
    date: date = Field(..., alias="Date")
    customer_name: str = Field(..., alias="Customer Name")
    gstin: Optional[str] = Field(None, alias="GSTIN") # Using string here for initial parsing, can be validated later
    total_amount: float = Field(..., alias="Total Amount")
    taxable_value: float = Field(..., alias="Taxable Value")
    tax_amount: float = Field(..., alias="Tax Amount")
    gst_rate: float = Field(..., alias="GST Rate (%)")

    class Config:
        populate_by_name = True
