"""Turbify Store API client implementation."""

import xml.etree.ElementTree as ET
from typing import Dict, Any, List, Union, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .base import BaseAPIClient
from ..config import get_config
from ..models import APIResponse, ItemData
from ..utils.xml_helpers import XMLBuilder, XMLParser
from ..utils.exceptions import APIError, ConfigurationError


class TurbifyStoreAPIClient(BaseAPIClient):
    """Turbify Store Catalog API client."""
    
    def __init__(self):
        """Initialize the Turbify Store API client."""
        self.config = get_config()
        
        if not self.config.is_configured:
            raise ConfigurationError("Turbify Store credentials not configured")
        
        # Set up HTTP session with retries
        self.session = requests.Session()
        retries = Retry(
            total=self.config.max_retries,
            backoff_factor=self.config.backoff_factor,
            status_forcelist=[500, 502, 503, 504]
        )
        self.session.mount('https://', HTTPAdapter(max_retries=retries))
        
        # Initialize XML helpers
        self.xml_builder = XMLBuilder(
            store_id=self.config.store_id,
            contract_token=self.config.contract_token,
            api_version=self.config.api_version
        )
        self.xml_parser = XMLParser()
    
    def _make_api_call(self, endpoint: str, verb: str, resource_list: List[ET.Element]) -> APIResponse:
        """Make API call to Turbify Catalog API and parse response."""
        url = self.config.api_base + endpoint
        request_xml = self.xml_builder.build_request(verb, resource_list)
        
        try:
            response = self.session.post(
                url,
                data=request_xml,
                headers={'Content-Type': 'application/xml'},
                timeout=self.config.request_timeout
            )
            response.raise_for_status()
            
            # Parse XML into intermediate dictionary
            parsed_dict = self.xml_parser.parse_response(response.text)
            
            # Convert item data to Item models
            if "items" in parsed_dict:
                parsed_dict["items"] = self._convert_xml_to_items(parsed_dict)
            
            # Convert to Pydantic model
            return APIResponse(**parsed_dict)
            
        except requests.exceptions.RequestException as e:
            raise APIError(f"Request failed: {str(e)}")
        except Exception as e:
            raise APIError(f"API call failed: {str(e)}")
        
    def _convert_xml_to_items(self, parsed_response: Dict) -> List[Item]:
        """Convert raw XML response to list of Item models."""
        items = []
        if parsed_response.get("items"):
            for item_data in parsed_response["items"]:
                try:
                    # Create Item instance from XML data
                    item = Item(**item_data)
                    items.append(item)
                except Exception as e:
                    # Log conversion errors but continue processing
                    print(f"Error converting item data: {item_data}, error: {str(e)}")
        return items
    
    def create_item(self, item_data: ItemData) -> APIResponse:
        """Create a single item in the catalog."""
        item_element = self.xml_builder.build_item_element(item_data)
        
        item_list = ET.Element("ItemList")
        item_list.append(item_element)
        
        catalog = ET.Element("Catalog")
        catalog.append(item_list)
        
        return self._make_api_call("Catalog", "create", [catalog])
    
    def update_item(self, item_id: str, item_data: ItemData) -> APIResponse:
        """Update an existing item in the catalog."""
        # Ensure item ID is included
        update_data = {**item_data, "id": item_id}
        item_element = self.xml_builder.build_item_element(
            update_data, 
            include_empty=False  # Only include fields with values
        )
        
        item_list = ET.Element("ItemList")
        item_list.append(item_element)
        
        catalog = ET.Element("Catalog")
        catalog.append(item_list)
        
        return self._make_api_call("Catalog", "update", [catalog])
    
    def delete_item(self, item_id: str) -> APIResponse:
        """Delete an item from the catalog."""
        item_id_list = ET.Element("ItemIDList")
        id_element = ET.SubElement(item_id_list, "ID")
        id_element.text = item_id
        
        catalog = ET.Element("Catalog")
        catalog.append(item_id_list)
        
        return self._make_api_call("Catalog", "delete", [catalog])
    
    ## Query Methods ##
    
    def simple_search(
        self, 
        keyword: str, 
        start_index: int = 1, 
        end_index: int = 100
    ) -> APIResponse:
        """Perform a simple keyword search."""
        # Validate search limits
        end_index = min(end_index, self.config.max_search_limit)
        
        catalog_query = ET.Element("CatalogQuery")
        simple_search = ET.SubElement(catalog_query, "SimpleSearch")
        
        ET.SubElement(simple_search, "StartIndex").text = str(start_index)
        ET.SubElement(simple_search, "EndIndex").text = str(end_index)
        ET.SubElement(simple_search, "Keyword").text = keyword

        return self._make_api_call("CatalogQuery", "get", [catalog_query])

    def get_item_details(
        self, 
        item_ids: Union[str, List[str]], 
        attributes_type: str = "all"
    ) -> APIResponse:
        """
        Get detailed information for specific item IDs.
        
        Args:
            item_ids: Single item ID or list of item IDs
            attributes_type: Type of attributes to fetch - "all", "mandatory", "store", "shopping", or "custom"
        """
        valid_attributes = {"all", "mandatory", "store", "shopping", "custom"}
        if attributes_type not in valid_attributes:
            raise ValueError(f"Invalid attributes_type. Must be one of: {valid_attributes}")
        
        # Ensure item_ids is a list
        if isinstance(item_ids, str):
            item_ids = [item_ids]
        
        catalog_query = ET.Element("CatalogQuery")
        item_query_list = ET.SubElement(catalog_query, "ItemQueryList")
        
        # Add each item ID
        for item_id in item_ids:
            item_id_list = ET.SubElement(item_query_list, "ItemIDList")
            ET.SubElement(item_id_list, "ID").text = item_id
        
        # Set attributes type
        ET.SubElement(item_query_list, "AttributesType").text = attributes_type
        
        return self._make_api_call("CatalogQuery", "get", [catalog_query])
    
    def advanced_search(
        self,
        criteria_list: List[Dict[str, str]],
        match_type: str = "all",
        table_id: Optional[str] = None,
        start_index: int = 1,
        end_index: int = 100
    ) -> APIResponse:
        """
        Perform advanced search with multiple criteria.
        
        Args:
            criteria_list: List of search criteria dicts with keys: attribute, operator, value
            match_type: "all" (AND) or "any" (OR) for combining criteria
            table_id: Optional table ID to search within
            start_index: Starting index for pagination
            end_index: Ending index for pagination
        """
        if match_type not in {"all", "any"}:
            raise ValueError("match_type must be 'all' or 'any'")
        
        if len(criteria_list) > 5:
            raise ValueError("Maximum of 5 search criteria allowed")
        
        if not criteria_list:
            raise ValueError("At least one search criterion is required")
        
        # Validate search limits
        end_index = min(end_index, self.config.max_search_limit)
        
        catalog_query = ET.Element("CatalogQuery")
        advanced_search = ET.SubElement(catalog_query, "AdvancedSearch")
        
        ET.SubElement(advanced_search, "StartIndex").text = str(start_index)
        ET.SubElement(advanced_search, "EndIndex").text = str(end_index)
        
        filter_elem = ET.SubElement(advanced_search, "Filter")
        ET.SubElement(filter_elem, "Match").text = match_type
        
        criteria_list_elem = ET.SubElement(filter_elem, "CriteriaList")
        
        for criteria in criteria_list:
            if not all(key in criteria for key in ["attribute", "operator", "value"]):
                raise ValueError("Each criteria must have 'attribute', 'operator', and 'value'")
            
            criteria_elem = ET.SubElement(criteria_list_elem, "Criteria")
            
            if table_id:
                ET.SubElement(criteria_elem, "TableId").text = table_id
            
            ET.SubElement(criteria_elem, "Attribute").text = criteria["attribute"]
            ET.SubElement(criteria_elem, "Operator").text = criteria["operator"].lower()
            ET.SubElement(criteria_elem, "Value").text = str(criteria["value"])
        return self._make_api_call("CatalogQuery", "get", [catalog_query])

    ## Batch Operations Methods ##

    def batch_create_items(self, items_data: List[ItemData]) -> APIResponse:
        """Create multiple items in a single API call."""
        if len(items_data) > self.config.max_items_per_call:
            raise ValueError(f"Cannot create more than {self.config.max_items_per_call} items at once")
        
        item_list = ET.Element("ItemList")
        
        for item_data in items_data:
            item_element = self.xml_builder.build_item_element(item_data)
            item_list.append(item_element)
        
        catalog = ET.Element("Catalog")
        catalog.append(item_list)
        
        return self._make_api_call("Catalog", "create", [catalog])
    
    def batch_update_items(self, items_data: List[ItemData]) -> APIResponse:
        """Update multiple items in a single API call."""
        if len(items_data) > self.config.max_items_per_call:
            raise ValueError(f"Cannot update more than {self.config.max_items_per_call} items at once")
        
        item_list = ET.Element("ItemList")
        
        for item_data in items_data:
            if "id" not in item_data:
                raise ValueError("All items must have an 'id' field for batch update")
            
            item_element = self.xml_builder.build_item_element(item_data, include_empty=False)
            item_list.append(item_element)
        
        catalog = ET.Element("Catalog")
        catalog.append(item_list)
        
        return self._make_api_call("Catalog", "update", [catalog])
    
    def batch_delete_items(self, item_ids: List[str]) -> APIResponse:
        """Delete multiple items in a single API call."""
        if len(item_ids) > self.config.max_items_per_call:
            raise ValueError(f"Cannot delete more than {self.config.max_items_per_call} items at once")
        
        item_id_list = ET.Element("ItemIDList")
        
        for item_id in item_ids:
            id_element = ET.SubElement(item_id_list, "ID")
            id_element.text = item_id
        
        catalog = ET.Element("Catalog")
        catalog.append(item_id_list)
        
        return self._make_api_call("Catalog", "delete", [catalog])
