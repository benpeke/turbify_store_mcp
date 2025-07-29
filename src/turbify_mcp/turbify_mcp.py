import os
import asyncio
from typing import List, Optional, Dict, Any
import xml.etree.ElementTree as ET
from xml.dom import minidom
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import json

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

# Initialize FastMCP server
mcp = FastMCP("Turbify Store MCP Server")

# Configuration
class Config:
    TURBIFY_STORE_ID = os.getenv("TURBIFY_STORE_ID", "your_store_id")
    TURBIFY_CONTRACT_TOKEN = os.getenv("TURBIFY_CONTRACT_TOKEN", "your_contract_token")
    TURBIFY_API_BASE = "https://{store_id}.catalog.store.turbifyapis.com/V1/"
    MAX_ITEMS_PER_CALL = 100

# Data Models
class ItemCreate(BaseModel):
    id: str = Field(..., description="Unique item identifier")
    name: str = Field(..., description="Item name")
    table_id: str = Field(..., description="Table ID the item belongs to")
    price: float = Field(..., description="Item price")
    sale_price: Optional[float] = Field(None, description="Sale price if applicable")
    orderable: str = Field("yes", description="Is item orderable (yes/no)")
    taxable: str = Field("yes", description="Is item taxable (yes/no)")

class ItemUpdate(BaseModel):
    name: Optional[str] = Field(None, description="Item name")
    price: Optional[float] = Field(None, description="Item price")
    sale_price: Optional[float] = Field(None, description="Sale price if applicable")
    orderable: Optional[str] = Field(None, description="Is item orderable (yes/no)")
    taxable: Optional[str] = Field(None, description="Is item taxable (yes/no)")

class SearchQuery(BaseModel):
    keyword: str = Field(..., description="Keyword for simple search")
    start_index: int = Field(1, ge=1, description="Start index for pagination")
    end_index: int = Field(1000, le=1000, description="End index for pagination")

# Turbify API Client
class TurbifyAPIClient:
    def __init__(self):
        self.session = requests.Session()
        retries = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[500, 502, 503, 504]
        )
        self.session.mount('https://', HTTPAdapter(max_retries=retries))
    
    def _build_request_xml(self, verb: str, resource_list: list) -> str:
        """Build XML request according to Turbify API specs"""
        root = ET.Element("ystorewsRequest")
        
        ET.SubElement(root, "Version").text = "1.0"
        ET.SubElement(root, "StoreID").text = Config.TURBIFY_STORE_ID
        
        security_header = ET.SubElement(root, "SecurityHeader")
        ET.SubElement(security_header, "PartnerStoreContractToken").text = Config.TURBIFY_CONTRACT_TOKEN
        
        ET.SubElement(root, "Verb").text = verb.lower()
        
        resource_list_elem = ET.SubElement(root, "ResourceList")
        for resource in resource_list:
            resource_list_elem.append(resource)
        
        rough_string = ET.tostring(root, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")
    
    def _parse_response(self, xml_response: str) -> dict:
        """Parse XML response from Turbify API"""
        try:
            root = ET.fromstring(xml_response)
            response = {"status": "success"}
            
            # Handle errors
            if root.find('ErrorMessages') is not None:
                response["status"] = "error"
                response["errors"] = [
                    {
                        "code": error.find('Code').text,
                        "message": error.find('Message').text
                    }
                    for error in root.find('ErrorMessages').findall('Error')
                ]
                return response
            
            # Handle success messages
            if root.find('InfoMessages') is not None:
                response["messages"] = [
                    {
                        "code": info.find('Code').text,
                        "message": info.find('Message').text
                    }
                    for info in root.find('InfoMessages').findall('Info')
                ]
            
            # Handle item data
            if root.find('ResponseResourceList') is not None:
                catalog = root.find('ResponseResourceList').find('Catalog')
                if catalog is not None:
                    if catalog.find('ItemList') is not None:
                        response["items"] = [
                            {child.tag: child.text for child in item}
                            for item in catalog.find('ItemList').findall('Item')
                        ]
                    elif catalog.find('ItemIDList') is not None:
                        response["item_ids"] = [
                            id_elem.text for id_elem in catalog.find('ItemIDList').findall('ID')
                        ]
            
            return response
            
        except ET.ParseError as e:
            return {
                "status": "error",
                "errors": [{"code": "PARSE_ERROR", "message": str(e)}]
            }
    
    def _make_api_call(self, endpoint: str, verb: str, resource_list: list) -> dict:
        """Make API call to Turbify Catalog API"""
        url = Config.TURBIFY_API_BASE.format(store_id=Config.TURBIFY_STORE_ID) + endpoint
        request_xml = self._build_request_xml(verb, resource_list)
        
        try:
            response = self.session.post(
                url,
                data=request_xml,
                headers={'Content-Type': 'application/xml'},
                timeout=30
            )
            response.raise_for_status()
            return self._parse_response(response.text)
        except requests.exceptions.RequestException as e:
            return {
                "status": "error",
                "errors": [{"code": "REQUEST_ERROR", "message": str(e)}]
            }
    
    def create_item(self, item_data: dict) -> dict:
        """Create a single item"""
        item = ET.Element("Item")
        ET.SubElement(item, "ID").text = item_data["id"]
        ET.SubElement(item, "Name").text = item_data["name"]
        ET.SubElement(item, "TableId").text = item_data["table_id"]
        
        if "price" in item_data:
            ET.SubElement(item, "Price").text = str(item_data["price"])
        
        if "sale_price" in item_data and item_data["sale_price"] is not None:
            ET.SubElement(item, "SalePrice").text = str(item_data["sale_price"])
        
        if "orderable" in item_data:
            ET.SubElement(item, "Orderable").text = item_data["orderable"]
        
        if "taxable" in item_data:
            ET.SubElement(item, "Taxable").text = item_data["taxable"]
        
        item_list = ET.Element("ItemList")
        item_list.append(item)
        catalog = ET.Element("Catalog")
        catalog.append(item_list)
        
        return self._make_api_call("Catalog", "create", [catalog])
    
    def update_item(self, item_id: str, item_data: dict) -> dict:
        """Update a single item"""
        item = ET.Element("Item")
        ET.SubElement(item, "ID").text = item_id
        
        if "name" in item_data and item_data["name"] is not None:
            ET.SubElement(item, "Name").text = item_data["name"]
        
        if "price" in item_data and item_data["price"] is not None:
            ET.SubElement(item, "Price").text = str(item_data["price"])
        
        if "sale_price" in item_data and item_data["sale_price"] is not None:
            ET.SubElement(item, "SalePrice").text = str(item_data["sale_price"])
        
        if "orderable" in item_data and item_data["orderable"] is not None:
            ET.SubElement(item, "Orderable").text = item_data["orderable"]
        
        if "taxable" in item_data and item_data["taxable"] is not None:
            ET.SubElement(item, "Taxable").text = item_data["taxable"]
        
        item_list = ET.Element("ItemList")
        item_list.append(item)
        catalog = ET.Element("Catalog")
        catalog.append(item_list)
        
        return self._make_api_call("Catalog", "update", [catalog])
    
    def delete_item(self, item_id: str) -> dict:
        """Delete a single item"""
        item_id_list = ET.Element("ItemIDList")
        ET.SubElement(item_id_list, "ID").text = item_id
        
        catalog = ET.Element("Catalog")
        catalog.append(item_id_list)
        
        return self._make_api_call("Catalog", "delete", [catalog])
    
    def simple_search(self, keyword: str, start_index: int = 1, end_index: int = 1000) -> dict:
        """Perform simple search"""
        catalog_query = ET.Element("CatalogQuery")
        
        simple_search = ET.SubElement(catalog_query, "SimpleSearch")
        ET.SubElement(simple_search, "StartIndex").text = str(start_index)
        ET.SubElement(simple_search, "EndIndex").text = str(end_index)
        ET.SubElement(simple_search, "Keyword").text = keyword
        
        return self._make_api_call("CatalogQuery", "get", [catalog_query])

# Global client instance
turbify_client = TurbifyAPIClient()

# MCP Tools
@mcp.tool()
def create_catalog_item(
    item_id: str,
    name: str,
    table_id: str,
    price: float,
    sale_price: Optional[float] = None,
    orderable: str = "yes",
    taxable: str = "yes"
) -> str:
    """
    Create a new item in the Turbify Store catalog.
    
    Args:
        item_id: Unique identifier for the item
        name: Display name of the item
        table_id: Table ID the item belongs to
        price: Regular price of the item
        sale_price: Optional sale price
        orderable: Whether item can be ordered ("yes" or "no")
        taxable: Whether item is taxable ("yes" or "no")
    
    Returns:
        JSON string with operation result
    """
    item_data = {
        "id": item_id,
        "name": name,
        "table_id": table_id,
        "price": price,
        "sale_price": sale_price,
        "orderable": orderable,
        "taxable": taxable
    }
    
    response = turbify_client.create_item(item_data)
    return json.dumps(response, indent=2)

@mcp.tool()
def update_catalog_item(
    item_id: str,
    name: Optional[str] = None,
    price: Optional[float] = None,
    sale_price: Optional[float] = None,
    orderable: Optional[str] = None,
    taxable: Optional[str] = None
) -> str:
    """
    Update an existing item in the Turbify Store catalog.
    
    Args:
        item_id: ID of the item to update
        name: New name for the item (optional)
        price: New price for the item (optional)
        sale_price: New sale price (optional)
        orderable: Whether item can be ordered (optional)
        taxable: Whether item is taxable (optional)
    
    Returns:
        JSON string with operation result
    """
    # Filter out None values
    item_data = {k: v for k, v in {
        "name": name,
        "price": price,
        "sale_price": sale_price,
        "orderable": orderable,
        "taxable": taxable
    }.items() if v is not None}
    
    response = turbify_client.update_item(item_id, item_data)
    return json.dumps(response, indent=2)

@mcp.tool()
def delete_catalog_item(item_id: str) -> str:
    """
    Delete an item from the Turbify Store catalog.
    
    Args:
        item_id: ID of the item to delete
    
    Returns:
        JSON string with operation result
    """
    response = turbify_client.delete_item(item_id)
    return json.dumps(response, indent=2)

@mcp.tool()
def search_catalog_items(
    keyword: str,
    start_index: int = 1,
    end_index: int = 100
) -> str:
    """
    Search for items in the Turbify Store catalog.
    
    Args:
        keyword: Search keyword
        start_index: Starting index for pagination (default: 1)
        end_index: Ending index for pagination (default: 100, max: 1000)
    
    Returns:
        JSON string with search results
    """
    if end_index > 1000:
        end_index = 1000
    
    response = turbify_client.simple_search(keyword, start_index, end_index)
    return json.dumps(response, indent=2)

@mcp.tool()
def get_store_config() -> str:
    """
    Get the current Turbify Store configuration.
    
    Returns:
        JSON string with store configuration
    """
    config = {
        "store_id": Config.TURBIFY_STORE_ID,
        "api_base": Config.TURBIFY_API_BASE.format(store_id=Config.TURBIFY_STORE_ID),
        "max_items_per_call": Config.MAX_ITEMS_PER_CALL,
        "contract_token_configured": bool(Config.TURBIFY_CONTRACT_TOKEN and Config.TURBIFY_CONTRACT_TOKEN != "your_contract_token")
    }
    return json.dumps(config, indent=2)

# Resources (for providing information about the Turbify Store API)
@mcp.resource("turbify-store://api-docs")
async def turbify_store_api_docs() -> str:
    """Documentation for the Turbify Store Catalog API"""
    return """
# Turbify Store Catalog API Documentation

## Overview
This MCP server provides tools to interact with the Turbify Store Catalog API for managing your store's inventory.

## Available Tools

### create_catalog_item
Create a new item in your catalog.
- **item_id**: Unique identifier (required)
- **name**: Item display name (required)
- **table_id**: Category/table ID (required)
- **price**: Regular price (required)
- **sale_price**: Sale price (optional)
- **orderable**: "yes" or "no" (default: "yes")
- **taxable**: "yes" or "no" (default: "yes")

### update_catalog_item
Update an existing item.
- **item_id**: ID of item to update (required)
- All other parameters are optional

### delete_catalog_item
Remove an item from your catalog.
- **item_id**: ID of item to delete (required)

### search_catalog_items
Search for items in your catalog.
- **keyword**: Search term (required)
- **start_index**: Pagination start (default: 1)
- **end_index**: Pagination end (default: 100, max: 1000)

### get_store_config
View current store configuration and API settings.

## Environment Variables Required
- **TURBIFY_STORE_ID**: Your Turbify Store ID
- **TURBIFY_CONTRACT_TOKEN**: Your contract token for API access

## Error Handling
All tools return JSON responses with status information. Check the "status" field:
- "success": Operation completed successfully
- "error": Operation failed, check "errors" array for details
"""

def main():
    """Main entry point for the MCP server"""
    mcp.run()

if __name__ == "__main__":
    main()