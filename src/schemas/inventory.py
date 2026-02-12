from pydantic import BaseModel, Field

class InventoryRecord(BaseModel):
    sku: str = Field(..., alias="SKU")
    item_name: str = Field(..., alias="Item Name")
    system_stock: int = Field(..., alias="System Stock")
    physical_stock: int = Field(..., alias="Physical Stock")

    class Config:
        populate_by_name = True
