"""Turbify Store API client implementation using generated dataclasses."""

import xml.etree.ElementTree as ET
from typing import Dict, Any, List, Union, Optional, TypeVar, Type
import requests
import logging
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from dataclasses import asdict
from xsdata.formats.dataclass.context import XmlContext
from xsdata.formats.dataclass.parsers import XmlParser
from xsdata.formats.dataclass.serializers import XmlSerializer

from turbify_mcp.client.base import BaseAPIClient
from turbify_mcp.models import APIResponse, CatalogItem
from turbify_mcp.utils.config import get_config
from turbify_mcp.utils.exceptions import APIError, ConfigurationError

# Import the generated dataclasses
from ..models.catalog import (
    OptionType, YstorewsRequest, YstorewsResponseType, SecurityHeaderType, 
    RequestResourceListType, CatalogType, ItemListType, ItemType,
    CatalogQueryType, SimpleSearchType, AdvancedSearchType,
    ItemQueryListType, ItemIdlistType, FilterType, CriteriaListType,
    CriteriaType, ItemCodeListType, ItemCodeOptionType, CodeType,
    CustomDataType
)

# Create context and parser/serializer
context = XmlContext()
parser = XmlParser(context=context)
serializer = XmlSerializer(context=context)

T = TypeVar('T')


class TurbifyStoreAPIClient(BaseAPIClient):
    """Turbify Store Catalog API client using generated dataclasses."""
    
    def __init__(self):
        """Initialize the Turbify Store API client."""
        self.config = get_config()
        
        if not self.config.is_configured:
            raise ConfigurationError("Turbify Store credentials not configured")
        
        # Initialize logger
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.DEBUG)
        
        # Set up HTTP session with retries
        self.session = requests.Session()
        retries = Retry(
            total=self.config.max_retries,
            backoff_factor=self.config.backoff_factor,
            status_forcelist=[500, 502, 503, 504]
        )
        self.session.mount('https://', HTTPAdapter(max_retries=retries))
        
        # Initialize converters
        self.parser = XmlParser(context=XmlContext())
        self.serializer = XmlSerializer(context=XmlContext())

        
    def _parse_ystorews_for_mcp(self, xml_response: str) -> Dict[str, Any]:
        """
        Parse ystorews XML response and return a clean dictionary for MCP clients.
        
        Args:
            xml_response: The full XML response string
            
        Returns:
            Dictionary with structured data ready for JSON serialization
        """
        try:
            # Parse the full response
            full_response = self.parser.from_string(xml_response, YstorewsResponseType)
            
            if not full_response:
                return {"error": "Failed to parse XML response"}
            
            # Convert dataclass objects to dictionaries
            response_resource_list = asdict(full_response.response_resource_list) if full_response.response_resource_list else None
            
            # Build result dictionary
            result = {
                "version": full_response.version,
                "request_id": full_response.request_id,
                "success": True,
                "errors": [],
                "warnings": [],
                "info": [],
                "data": response_resource_list
            }

            # Extract error messages
            if full_response.error_messages:
                result["success"] = False
                result["errors"] = self._extract_messages(full_response.error_messages)
            
            # Extract warning messages
            if full_response.warning_messages:
                result["warnings"] = self._extract_messages(full_response.warning_messages)

            # Extract info messages
            if full_response.info_messages:
                result["info"] = self._extract_messages(full_response.info_messages)
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": f"XML parsing failed: {str(e)}",
                "errors": [str(e)],
                "warnings": [],
                "data": None
            }
        
    def _extract_messages(self, message_list) -> List[Dict[str, str]]:
        """Extract error/warning messages with codes into a list of objects."""
        messages = []
        # Handle different message list structures
        if hasattr(message_list, 'error'):
            # ErrorResourceListType structure
            for error in message_list.error:
                messages.append({
                    "code": error.code if hasattr(error, 'code') else None,
                    "message": error.message if hasattr(error, 'message') else str(error)
                })
        elif hasattr(message_list, 'warning'):
            # WarningResourceListType structure
            for warning in message_list.warning:
                messages.append({
                    "code": warning.code if hasattr(warning, 'code') else None,
                    "message": warning.message if hasattr(warning, 'message') else str(warning)
                })
        elif hasattr(message_list, 'info'):
            # InfoResourceListType structure
            for info in message_list.info:
                messages.append({
                    "code": info.code if hasattr(info, 'code') else None,
                    "message": info.message if hasattr(info, 'message') else str(info)
                })
        else:
            # Fallback for simple message structures
            messages.append({
                "code": message_list.code if hasattr(message_list, 'code') else None,
                "message": message_list.message if hasattr(message_list, 'message') else str(message_list)
            })
        return messages
    
    def _extract_nested_element(self, xml_response: str, target_class: Type[T], element_name: str = "Catalog") -> Optional[T]:
        """
        Extract a specific nested element from the ystorews response using object navigation.
        
        Args:
            xml_response: The full XML response string
            target_class: The dataclass type to parse the nested content into
            element_name: The name of the element to extract (default: "Catalog")
            
        Returns:
            Parsed object of target_class type, or None if parsing fails
            
        Example:
            catalog = extract_nested_element(xml_string, CatalogType, "Catalog")
        """
        try:
            # Parse the full response first
            full_response = self.parser.from_string(xml_response, YstorewsResponseType)
            
            if not full_response or not full_response.response_resource_list:
                raise ValueError("Invalid response or missing ResponseResourceList")
            
            errors = []
            if full_response.error_messages:
                # Extract error messages if they exist
                errors.append("Response contains error messages")
            
            if full_response.warning_messages:
                errors.append("Response contains warning messages")
            
            resource_list = full_response.response_resource_list
            
            # Extract the nested element based on element_name
            nested_element = None
            if element_name.lower() == "catalog":
                nested_element = getattr(resource_list, 'catalog', None)
            elif element_name.lower() == "itemlist":
                catalog = getattr(resource_list, 'catalog', None)
                nested_element = getattr(catalog, 'item_list', None) if catalog else None
            elif element_name.lower() == "itemidlist":
                catalog = getattr(resource_list, 'catalog', None)
                nested_element = getattr(catalog, 'item_idlist', None) if catalog else None
            elif element_name.lower() == "records":
                catalog = getattr(resource_list, 'catalog', None)
                nested_element = getattr(catalog, 'records', None) if catalog else None
            else:
                # Generic attribute access for other elements
                nested_element = getattr(resource_list, element_name.lower(), None)
            
            # Validate that we got the expected type
            if nested_element is not None and isinstance(nested_element, target_class):
                return nested_element
            elif nested_element is not None:
                # Type mismatch - log warning but still return (with type annotation)
                self.logger.warning(f"Expected {target_class.__name__}, got {type(nested_element).__name__}")
                return nested_element
            else:
                self.logger.warning(f"Element '{element_name}' not found or is None")
                return None
            
        except Exception as e:
            self.logger.error(f"Error extracting nested element: {e}")
            return None

    def _object_to_xml(self, obj) -> str:
        """Convert Python object to XML string"""
        return self.serializer.render(obj)

    def _create_base_request(self, verb: str) -> YstorewsRequest:
        """Create base request structure."""
        security_header = SecurityHeaderType(
            partner_store_contract_token=self.config.contract_token
        )

        return YstorewsRequest(
            version=self.config.api_version,
            store_id=self.config.store_id,
            security_header=security_header,
            verb=verb,
            resource_list=None  # Will be set by specific methods
        )
    
    def _item_data_to_item_type(self, item_data: CatalogItem) -> ItemType:
        """Convert CatalogItem to ItemType dataclass."""
        # Handle None item_data
        if item_data is None:
            raise ValueError("item_data cannot be None")
        
        # Convert Pydantic models to ItemType objects
        # Handle custom data
        custom_data = [
            CustomDataType(name=cd.name, value=cd.value) 
            for cd in item_data.custom_data
        ] if item_data.custom_data else []
        
        # Handle options
        option_list = [
            OptionType(name=opt.name, value_list=opt.value_list)
            for opt in item_data.options
        ] if item_data.options else None
        
        return ItemType(
            id=item_data.id,
            name=item_data.name,
            price=str(item_data.price) if item_data.price is not None else None,
            orderable="yes" if item_data.orderable else "no",
            taxable="yes" if item_data.taxable else "no",
            table_id=item_data.table_id,
            sale_price=str(item_data.sale_price) if item_data.sale_price is not None else None,
            ship_weight=str(item_data.ship_weight) if item_data.ship_weight is not None else None,
            headline=item_data.headline,
            caption=item_data.caption,
            abstract=item_data.abstract,
            manufacturer=item_data.manufacturer,
            brand=item_data.brand,
            gender=item_data.gender,
            color=item_data.color,
            size=item_data.size,
            availability=item_data.availability,
            classification=item_data.classification,
            condition=item_data.condition,
            upc=item_data.upc,
            manufacturer_part_number=item_data.manufacturer_part_number,
            model_number=item_data.model_number,
            isbn=item_data.isbn,
            ean=item_data.ean,
            merchant_category=item_data.merchant_category,
            need_bill="yes" if item_data.need_bill else "no" if item_data.need_bill is not None else None,
            need_payment="yes" if item_data.need_payment else "no" if item_data.need_payment is not None else None,
            personalization_charge=str(item_data.personalization_charge) if item_data.personalization_charge is not None else None,
            msrp=item_data.msrp,
            product_url=item_data.product_url,
            inyshopping="yes" if item_data.inyshopping else "no" if item_data.inyshopping is not None else None,
            yahoo_shopping_category=item_data.yahoo_shopping_category,
            age_group=item_data.age_group,
            age_range=item_data.age_range,
            medium=item_data.medium,
            style_number=item_data.style_number,
            style=item_data.style,
            promo_text=item_data.promo_text,
            gift_cert="yes" if item_data.gift_cert else "no" if item_data.gift_cert is not None else None,
            custom_data=custom_data,
            option_list=option_list
        )

    
    def _build_item_code_list(self, options_data: List[Dict]) -> List[ItemCodeListType]:
        """Build item code list from options data."""
        item_code_lists = []
        for option in options_data:
            options_list = []
            for opt in option.get('options', []):
                options_list.append(ItemCodeOptionType(
                    name=opt.get('name'),
                    value=opt.get('value')
                ))
            
            item_code_lists.append(ItemCodeListType(
                value=option.get('value'),
                item_code_option=options_list
            ))
        
        return item_code_lists
    
    def _make_api_call(self, endpoint: str, request_obj: YstorewsRequest) -> APIResponse:
        """Make API call using dataclass request object."""
        url = self.config.api_base + endpoint
        request_xml = self._object_to_xml(request_obj)
        
        self.logger.debug(f"Making API call to {endpoint}")
        self.logger.debug(f"Request verb: {request_obj.verb}")
        self.logger.debug(f"Request XML: {request_xml}")
        
        try:
            response = self.session.post(
                url,
                data=request_xml,
                headers={'Content-Type': 'application/xml'},
                timeout=self.config.request_timeout
            )
            response.raise_for_status()
            
            self.logger.debug(f"API call successful. Status: {response.status_code}")
            self.logger.debug(f"Response XML: {response.text}")
            
            return self._parse_ystorews_for_mcp(response.text)
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {str(e)}")
            raise APIError(f"Request failed: {str(e)}")
        except Exception as e:
            self.logger.error(f"API call failed: {str(e)}")
            raise APIError(f"API call failed: {str(e)}")

    ## Query Methods ##
    
    def simple_search(
        self, 
        keyword: str, 
        start_index: int = 1, 
        end_index: int = 100
    ) -> APIResponse:
        """Perform a simple keyword search."""
        self.logger.debug(f"Simple search: keyword='{keyword}', start_index={start_index}, end_index={end_index}")
        end_index = min(end_index, self.config.max_search_limit)
        
        # Create SimpleSearch
        simple_search = SimpleSearchType(
            start_index=str(start_index),
            end_index=str(end_index),
            keyword=keyword
        )
        
        # Create CatalogQuery
        catalog_query = CatalogQueryType(simple_search=simple_search)
        resource_list = RequestResourceListType(catalog_query=catalog_query)
        
        # Create request
        request = self._create_base_request("get")
        request.resource_list = resource_list
            
        # Make API call and get XML response
        response_dict = self._make_api_call("CatalogQuery", request)
        self.logger.debug(f"Item details raw response: {response_dict}")
        
        # Extract item IDs from the response
        item_ids = []
        if response_dict.get('success') and 'data' in response_dict:
            resource_list = response_dict['data']
            if resource_list and 'catalog' in resource_list:
                catalog = resource_list['catalog']
                if catalog and 'item_idlist' in catalog:
                    item_idlist = catalog['item_idlist']
                    if item_idlist and 'id' in item_idlist:
                        item_ids = item_idlist['id']
        
        # Return APIResponse with item IDs
        return APIResponse(
            status="success" if response_dict.get('success') else "error",
            item_ids=item_ids,
            errors=response_dict.get('errors', []),
            warnings=response_dict.get('warnings', [])
        )
    
    def get_item_details(
        self, 
        item_ids: Union[str, List[str]], 
        attributes_type: str = "all"
    ) -> APIResponse:
        """
        Get detailed information for specific item IDs.
        Returns a list of Items converted from the XML response.
        """
        self.logger.debug(f"Getting item details: ids={item_ids}, attributes_type={attributes_type}")
        valid_attributes = {"all", "mandatory", "store", "shopping", "custom"}
        if attributes_type not in valid_attributes:
            raise ValueError(f"Invalid attributes_type. Must be one of: {valid_attributes}")
        
        # Ensure item_ids is a list
        if isinstance(item_ids, str):
            item_ids = [item_ids]
        
        # Create ItemIDList
        item_idlist = ItemIdlistType(id=item_ids)
        
        # Create ItemQueryList
        item_query_list = ItemQueryListType(
            item_idlist=item_idlist,
            attributes_type=attributes_type
        )
        
        # Create CatalogQuery
        catalog_query = CatalogQueryType(item_query_list=item_query_list)
        resource_list = RequestResourceListType(catalog_query=catalog_query)
        
        # Create request
        request = self._create_base_request("get")
        request.resource_list = resource_list

        # Make API call and get XML response
        response_dict = self._make_api_call("CatalogQuery", request)
        self.logger.debug(f"Item details raw response: {response_dict}")
        
        # Extract items from the response
        items = []
        if response_dict.get('success') and 'data' in response_dict:
            resource_list = response_dict['data']
            if resource_list and 'catalog' in resource_list:
                catalog = resource_list['catalog']
                if catalog and 'item_list' in catalog:
                    item_list = catalog['item_list']
                    if item_list and 'item' in item_list:
                        raw_items = item_list['item']
                        # Convert each raw item to Item model
                        for raw_item in raw_items:
                            # Create a dictionary with the fields we want to map
                            item_dict = {
                                "ID": raw_item.get('id'),
                                "Name": raw_item.get('name'),
                                "Code": raw_item.get('code', {}).get('value') if raw_item.get('code') else None,
                                "Price": raw_item.get('price'),
                                "SalePrice": raw_item.get('sale_price'),
                                "ShipWeight": raw_item.get('ship_weight'),
                                "Orderable": raw_item.get('orderable'),
                                "Taxable": raw_item.get('taxable'),
                                # Add other fields as needed
                            }
                            # Add any custom data if present
                            if raw_item.get('custom_data'):
                                for custom_field in raw_item['custom_data']:
                                    item_dict[custom_field['name']] = custom_field['value']
                            items.append(item_dict)
        
        # Return APIResponse with list of items
        return APIResponse(
            status="success" if response_dict.get('success') else "error",
            items=items,
            errors=response_dict.get('errors', []),
            warnings=response_dict.get('warnings', [])
        )

        
    def advanced_search(
        self,
        criteria_list: List[Dict[str, str]],
        match_type: str = "all",
        table_id: Optional[str] = None,
        start_index: int = 1,
        end_index: int = 100
    ) -> APIResponse:
        """Perform advanced search with multiple criteria."""
        self.logger.debug(f"Advanced search: {len(criteria_list)} criteria, match_type={match_type}")
        if match_type not in {"all", "any"}:
            raise ValueError("match_type must be 'all' or 'any'")
        
        if len(criteria_list) > 5:
            raise ValueError("Maximum of 5 search criteria allowed")
        
        if not criteria_list:
            raise ValueError("At least one search criterion is required")
        
        end_index = min(end_index, self.config.max_search_limit)
        
        # Create criteria objects
        criteria_objects = []
        for criteria in criteria_list:
            if not all(key in criteria for key in ["attribute", "operator", "value"]):
                raise ValueError("Each criteria must have 'attribute', 'operator', and 'value'")
            
            criteria_obj = CriteriaType(
                table_id=table_id,
                attribute=criteria["attribute"],
                operator=criteria["operator"].lower(),
                value=str(criteria["value"])
            )
            criteria_objects.append(criteria_obj)
        
        # Create criteria list
        criteria_list_obj = CriteriaListType(criteria=criteria_objects)
        
        # Create filter
        filter_obj = FilterType(
            match=match_type,
            criteria_list=criteria_list_obj
        )
        
        # Create advanced search
        advanced_search = AdvancedSearchType(
            start_index=str(start_index),
            end_index=str(end_index),
            filter=filter_obj
        )
        
        # Create catalog query
        catalog_query = CatalogQueryType(advanced_search=advanced_search)
        resource_list = RequestResourceListType(catalog_query=catalog_query)
        
        # Create request
        request = self._create_base_request("get")
        request.resource_list = resource_list
            
        # Make API call and get XML response
        response_dict = self._make_api_call("CatalogQuery", request)
        self.logger.debug(f"Advanced search raw response: {response_dict}")
        
        # Extract item IDs from the response
        item_ids = []
        if response_dict.get('success') and 'data' in response_dict:
            resource_list = response_dict['data']
            if resource_list and 'catalog' in resource_list:
                catalog = resource_list['catalog']
                if catalog and 'item_idlist' in catalog:
                    item_idlist = catalog['item_idlist']
                    if item_idlist and 'id' in item_idlist:
                        item_ids = item_idlist['id']
        
        # Return APIResponse with item IDs
        return APIResponse(
            status="success" if response_dict.get('success') else "error",
            item_ids=item_ids,
            errors=response_dict.get('errors', []),
            warnings=response_dict.get('warnings', [])
        )
        
    def create_items(self, items_data: List[CatalogItem]) -> APIResponse:
        """Create multiple items in a single API call."""
        self.logger.debug(f"Batch create: {len(items_data)} items")
        if len(items_data) > self.config.max_items_per_call:
            raise ValueError(f"Cannot create more than {self.config.max_items_per_call} items at once")

        # Convert all ItemData to ItemType
        item_types = [self._item_data_to_item_type(item_data) for item_data in items_data]

        # Extract item IDs from input data
        item_ids = [item_data.id for item_data in items_data if hasattr(item_data, 'id') and item_data.id]

        # Build catalog structure
        item_list = ItemListType(item=item_types)
        catalog = CatalogType(item_list=item_list)
        resource_list = RequestResourceListType(catalog=catalog)
        
        # Create request
        request = self._create_base_request("create")
        request.resource_list = resource_list

        response_dict = self._make_api_call("Catalog", request)
    
        # Return APIResponse with item IDs
        return APIResponse(
            status="success" if response_dict.get('success') else "error",
            item_ids=item_ids,
            errors=response_dict.get('errors', []),
            warnings=response_dict.get('warnings', []),
            messages=response_dict.get('info', [])
        )
    
    def update_items(self, items_data: List[CatalogItem]) -> APIResponse:
        """Update multiple items in a single API call."""
        self.logger.debug(f"Batch update: {len(items_data)} items")
        if len(items_data) > self.config.max_items_per_call:
            raise ValueError(f"Cannot update more than {self.config.max_items_per_call} items at once")

        # Validate all items have IDs
        for item_data in items_data:
            if not hasattr(item_data, 'id') or not item_data.id:
                raise ValueError("All items must have an 'id' field for batch update")
        
        # Convert all ItemData to ItemType
        item_types = [self._item_data_to_item_type(item_data) for item_data in items_data]

        # Extract item IDs from input data
        item_ids = [item_data.id for item_data in items_data if hasattr(item_data, 'id') and item_data.id]

        # Build catalog structure
        item_list = ItemListType(item=item_types)
        catalog = CatalogType(item_list=item_list)
        resource_list = RequestResourceListType(catalog=catalog)

        # Update request
        request = self._create_base_request("update")
        request.resource_list = resource_list
        
        response_dict = self._make_api_call("Catalog", request)

        # Return APIResponse with item IDs
        return APIResponse(
            status="success" if response_dict.get('success') else "error",
            item_ids=item_ids,
            errors=response_dict.get('errors', []),
            warnings=response_dict.get('warnings', []),
            messages=response_dict.get('info', [])
        )

    def delete_items(self, item_ids: List[str]) -> APIResponse:
        """
        Delete multiple items in a single API call.
        """
        self.logger.debug(f"Batch delete: {len(item_ids)} items")
        if len(item_ids) > self.config.max_items_per_call:
            raise ValueError(f"Cannot delete more than {self.config.max_items_per_call} items at once")

        # Create ItemIDList
        item_idlist = ItemIdlistType(id=item_ids)
        catalog = CatalogType(item_idlist=item_idlist)
        resource_list = RequestResourceListType(catalog=catalog)
        
        # Create request
        request = self._create_base_request("delete")
        request.resource_list = resource_list

        response_dict = self._make_api_call("Catalog", request)

        # Return APIResponse with item IDs
        return APIResponse(
            status="success" if response_dict.get('success') else "error",
            item_ids=item_ids,
            errors=response_dict.get('errors', []),
            warnings=response_dict.get('warnings', []),
            messages=response_dict.get('info', [])
        )
