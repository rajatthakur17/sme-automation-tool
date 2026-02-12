from pydantic import BaseModel, Field, field_validator
import re

class GSTIN(BaseModel):
    gstin: str = Field(..., description="15-digit GST Identification Number")

    @field_validator('gstin')
    @classmethod
    def validate_gstin(cls, v: str) -> str:
        # Regex for GSTIN format:
        # 2 digits (State Code)
        # 5 letters (PAN)
        # 4 digits (PAN)
        # 1 letter (PAN)
        # 1 char (Entity Code)
        # 1 char (Default 'Z')
        # 1 char (Checksum)
        pattern = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid GSTIN format")
        return v
