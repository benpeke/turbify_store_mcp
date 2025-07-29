"""Data models for Turbify Store MCP Server."""

from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, validator
from enum import Enum


class OrderableStatus(str, Enum):
    """Item orderable status."""
    YES = "yes"
    NO = "no"


class TaxableStatus(str, Enum):
    """Item taxable status."""
    YES = "yes"
    NO = "no"


class APIStatus(str, Enum):
    """API response status."""
    SUCCESS = "success"
    ERROR = "error"


# Request Models
class ItemCreate(BaseModel):
    """Model for creating a new catalog item."""
    
    id: str = Field(..., description="Unique item identifier")
    name: str = Field(..., description="Item display name")
    table_id: str = Field(..., description="Table ID the item belongs to")
    price: float = Field(..., gt=0, description="Item price (must be positive)")
    sale_price: Optional[float] = Field(None, gt=0, description="Sale price (must be positive if provided)")
    orderable: OrderableStatus = Field(OrderableStatus.YES, description="Is item orderable")
    taxable: TaxableStatus = Field(TaxableStatus.YES, description="Is item taxable")
    
    @validator('sale_price')
    def validate_sale_price(cls, v, values):
        """Ensure sale price is less than regular price if provided."""
        if v is not None and 'price' in values and v >= values['price']:
            raise ValueError('Sale price must be less than regular price')
        return v


class ItemUpdate(BaseModel):
    """Model for updating an existing catalog item."""
    
    name: Optional[str] = Field(None, description="Item display name")
    price: Optional[float] = Field(None, gt=0, description="Item price (must be positive)")
    sale_price: Optional[float] = Field(None, gt=0, description="Sale price (must be positive if provided)")
    orderable: Optional[OrderableStatus] = Field(None, description="Is item orderable")
    taxable: Optional[TaxableStatus] = Field(None, description="Is item taxable")
    
    @validator('sale_price')
    def validate_sale_price(cls, v, values):
        """Ensure sale price is less than regular price if both provided."""
        if v is not None and 'price' in values and values['price'] is not None and v >= values['price']:
            raise ValueError('Sale price must be less than regular price')
        return v


class SearchQuery(BaseModel):
    """Model for catalog search queries."""
    
    keyword: str = Field(..., min_length=1, description="Search keyword")
    start_index: int = Field(1, ge=1, description="Start index for pagination")
    end_index: int = Field(100, ge=1, le=1000, description="End index for pagination")
    
    @validator('end_index')
    def validate_indices(cls, v, values):
        """Ensure end_index is greater than start_index."""
        if 'start_index' in values and v <= values['start_index']:
            raise ValueError('end_index must be greater than start_index')
        return v


# Response Models
class APIError(BaseModel):
    """API error information."""
    
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")


class APIMessage(BaseModel):
    """API success message information."""
    
    code: str = Field(..., description="Message code")
    message: str = Field(..., description="Message text")


class Item(BaseModel):
    """Catalog item information."""
    
    id: Optional[str] = Field(None, description="Item ID", alias="ID")
    name: Optional[str] = Field(None, description="Item name", alias="Name")
    code: Optional[str] = Field(None, description="Item code", alias="Code")
    price: Optional[float] = Field(None, description="Item price", alias="Price")
    sale_price: Optional[float] = Field(None, description="Sale price", alias="SalePrice")
    ship_weight: Optional[float] = Field(None, description="Shipping weight", alias="ShipWeight")
    orderable: Optional[bool] = Field(None, description="Orderable status", alias="Orderable")
    taxable: Optional[bool] = Field(None, description="Taxable status", alias="Taxable")
    
    @validator('price', 'sale_price', 'ship_weight', pre=True)
    def convert_numeric_fields(cls, value):
        """Convert string values to floats, handling empty strings and None"""
        if value in (None, ""):
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None
    
    class Config:
        extra = "allow"
        allow_population_by_field_name = True


class APIResponse(BaseModel):
    """Base API response model."""
    
    status: APIStatus = Field(..., description="Response status")
    errors: Optional[List[APIError]] = Field(None, description="List of errors if any")
    messages: Optional[List[APIMessage]] = Field(None, description="List of success messages")
    items: Optional[List[Item]] = Field(None, description="List of items (for search/get operations)")
    item_ids: Optional[List[str]] = Field(None, description="List of item IDs (for some operations)")
    
    @property
    def is_success(self) -> bool:
        """Check if the response indicates success."""
        return self.status == APIStatus.SUCCESS
    
    @property
    def error_messages(self) -> List[str]:
        """Get list of error messages."""
        if not self.errors:
            return []
        return [error.message for error in self.errors]
    
    @property
    def success_messages(self) -> List[str]:
        """Get list of success messages."""
        if not self.messages:
            return []
        return [message.message for message in self.messages]


class StoreConfig(BaseModel):
    """Store configuration information."""
    
    store_id: str = Field(..., description="Turbify Store ID")
    api_base: str = Field(..., description="API base URL")
    max_items_per_call: int = Field(..., description="Maximum items per API call")
    contract_token_configured: bool = Field(..., description="Whether contract token is configured")
    api_version: str = Field(..., description="API version")
    request_timeout: int = Field(..., description="Request timeout in seconds")


# Utility types
ItemData = Dict[str, Any]
XMLElement = Any  # xml.etree.ElementTree.Element, but avoiding import here
