"""Catalog management tools for Turbify Store MCP."""

import json
from typing import Optional, List

from ..client.turbify_api_client import TurbifyStoreAPIClient
from ..models import ItemCreate, ItemUpdate
from ..utils.exceptions import APIError


def register_catalog_tools(mcp):
    """Register catalog management tools with the MCP server."""
    
    # Initialize client (will be reused across tool calls)
    client = TurbifyStoreAPIClient()
    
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
            sale_price: Optional sale price (must be less than regular price)
            orderable: Whether item can be ordered ("yes" or "no")
            taxable: Whether item is taxable ("yes" or "no")
        
        Returns:
            JSON string with operation result
        """
        try:
            # Validate input using Pydantic model
            item_data = ItemCreate(
                id=item_id,
                name=name,
                table_id=table_id,
                price=price,
                sale_price=sale_price,
                orderable=orderable,
                taxable=taxable
            )
            
            # Make API call
            response = client.create_item(item_data.dict())
            
            return json.dumps({
                "status": response.status,
                "success": response.is_success,
                "messages": response.success_messages,
                "errors": response.error_messages,
                "item_id": item_id
            }, indent=2)
            
        except ValueError as e:
            return json.dumps({
                "status": "error",
                "success": False,
                "errors": [f"Validation error: {str(e)}"],
                "item_id": item_id
            }, indent=2)
        except APIError as e:
            return json.dumps({
                "status": "error",
                "success": False,
                "errors": [str(e)],
                "item_id": item_id
            }, indent=2)
    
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
        try:
            # Build update data, filtering out None values
            update_data = {
                k: v for k, v in {
                    "name": name,
                    "price": price,
                    "sale_price": sale_price,
                    "orderable": orderable,
                    "taxable": taxable
                }.items() if v is not None
            }
            
            if not update_data:
                return json.dumps({
                    "status": "error",
                    "success": False,
                    "errors": ["No update fields provided"],
                    "item_id": item_id
                }, indent=2)
            
            # Validate using Pydantic model
            item_update = ItemUpdate(**update_data)
            
            # Make API call
            response = client.update_item(item_id, item_update.dict(exclude_none=True))
            
            return json.dumps({
                "status": response.status,
                "success": response.is_success,
                "messages": response.success_messages,
                "errors": response.error_messages,
                "item_id": item_id,
                "updated_fields": list(update_data.keys())
            }, indent=2)
            
        except ValueError as e:
            return json.dumps({
                "status": "error",
                "success": False,
                "errors": [f"Validation error: {str(e)}"],
                "item_id": item_id
            }, indent=2)
        except APIError as e:
            return json.dumps({
                "status": "error",
                "success": False,
                "errors": [str(e)],
                "item_id": item_id
            }, indent=2)
    
    @mcp.tool()
    def delete_catalog_item(item_id: str) -> str:
        """
        Delete an item from the Turbify Store catalog.
        
        Args:
            item_id: ID of the item to delete
        
        Returns:
            JSON string with operation result
        """
        try:
            response = client.delete_item(item_id)
            
            return json.dumps({
                "status": response.status,
                "success": response.is_success,
                "messages": response.success_messages,
                "errors": response.error_messages,
                "item_id": item_id
            }, indent=2)
            
        except APIError as e:
            return json.dumps({
                "status": "error",
                "success": False,
                "errors": [str(e)],
                "item_id": item_id
            }, indent=2)
    
    @mcp.tool()
    def get_catalog_item(item_id: str) -> str:
        """
        Get details for a specific catalog item.
        
        Args:
            item_id: ID of the item to retrieve
        
        Returns:
            JSON string with item details
        """
        try:
            response = client.get_item(item_id)
            
            return json.dumps({
                "status": response.status,
                "success": response.is_success,
                "messages": response.success_messages,
                "errors": response.error_messages,
                "item_id": item_id,
                "item": response.items[0].dict() if response.items else None
            }, indent=2)
            
        except APIError as e:
            return json.dumps({
                "status": "error",
                "success": False,
                "errors": [str(e)],
                "item_id": item_id
            }, indent=2)
        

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

        try:
            response = client.simple_search(keyword, start_index, end_index)
            
            return json.dumps({
                "status": response.status,
                "success": response.is_success,
                "messages": response.success_messages,
                "errors": response.error_messages,
                "keyword": keyword,
                "item": response.items[0].dict() if response.items else None
            }, indent=2)
            
        except APIError as e:
            return json.dumps({
                "status": "error",
                "success": False,
                "errors": [str(e)],
                "keyword": keyword
            }, indent=2)



