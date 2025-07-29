import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, Any, List

class XMLBuilder:
    def __init__(self, store_id, contract_token, api_version):
        self.store_id = store_id
        self.contract_token = contract_token
        self.api_version = api_version

    def build_request(self, verb: str, resource_list: List[ET.Element]) -> str:
        """Build XML request according to Turbify API specs"""
        root = ET.Element("ystorewsRequest")
        
        ET.SubElement(root, "Version").text = self.api_version
        ET.SubElement(root, "StoreID").text = self.store_id
        
        security_header = ET.SubElement(root, "SecurityHeader")
        ET.SubElement(security_header, "PartnerStoreContractToken").text = self.contract_token
        
        ET.SubElement(root, "Verb").text = verb.lower()
        
        resource_list_elem = ET.SubElement(root, "ResourceList")
        for resource in resource_list:
            resource_list_elem.append(resource)
        
        rough_string = ET.tostring(root, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")

class XMLParser:
    def __init__(self):
        pass

    def parse_response(self, xml_response: str) -> dict:    
        """Parse XML response from Turbify API"""
        try:
            # Register namespaces to handle Yahoo's response format
            namespaces = {'ystorews': 'urn:yahoo:sbs:ystorews'}
            root = ET.fromstring(xml_response)
            response = {"status": "success"}
            
            # Handle errors - look in both default and namespaced locations
            error_messages = root.find('ErrorMessages') or root.find('ystorews:ErrorMessages', namespaces)
            if error_messages is not None:
                response["status"] = "error"
                response["errors"] = [
                    {
                        "code": error.find('Code').text,
                        "message": error.find('Message').text
                    }
                    for error in error_messages.findall('Error')
                ]
                return response
            
            # Handle success messages
            info_messages = root.find('InfoMessages') or root.find('ystorews:InfoMessages', namespaces)
            if info_messages is not None:
                response["messages"] = [
                    {
                        "code": info.find('Code').text,
                        "message": info.find('Message').text
                    }
                    for info in info_messages.findall('Info')
                ]
            
            # Handle item data - look for namespaced ResponseResourceList
            response_resource_list = root.find('ResponseResourceList') or root.find('ystorews:ResponseResourceList', namespaces)
            if response_resource_list is not None:
                catalog = response_resource_list.find('Catalog') or response_resource_list.find('ystorews:Catalog', namespaces)
                if catalog is not None:
                    # Handle detailed item list
                    item_list = catalog.find('ItemList') or catalog.find('ystorews:ItemList', namespaces)
                    if item_list is not None:
                        response["items"] = []
                        for item in item_list.findall('Item') or item_list.findall('ystorews:Item', namespaces):
                            item_data = {}
                            for child in item:
                                # Extract tag without namespace
                                tag = child.tag.split('}', 1)[-1] if '}' in child.tag else child.tag
                                
                                if child.text:
                                    # Convert known numeric fields
                                    if tag.lower() in ['price', 'saleprice', 'shipweight']:
                                        try:
                                            # Remove any non-numeric characters except decimal point
                                            cleaned_text = ''.join(c for c in child.text if c.isdigit() or c == '.')
                                            item_data[tag.lower()] = float(cleaned_text) if cleaned_text else None
                                        except ValueError:
                                            item_data[tag.lower()] = child.text.strip()
                                    # Convert boolean fields  
                                    elif tag.lower() in ['orderable', 'taxable']:
                                        item_data[tag.lower()] = child.text.strip().lower() in ['yes', '1', 'true']
                                    else:
                                        item_data[tag.lower()] = child.text.strip()
                                else:
                                    item_data[tag.lower()] = None
                            response["items"].append(item_data)
                    
                    # Handle item ID list (from search operations)
                    item_id_list = catalog.find('ItemIDList') or catalog.find('ystorews:ItemIDList', namespaces)
                    if item_id_list is not None:
                        response["item_ids"] = [
                            id_elem.text.strip() 
                            for id_elem in item_id_list.findall('ID') or item_id_list.findall('ystorews:ID', namespaces)
                        ]
                    
                    # Handle pagination information
                    records = catalog.find('Records') or catalog.find('ystorews:Records', namespaces)
                    if records is not None:
                        response["pagination"] = {}
                        start_index = records.find('StartIndex') or records.find('ystorews:StartIndex', namespaces)
                        if start_index is not None and start_index.text:
                            response["pagination"]["start_index"] = int(start_index.text)
                            
                        end_index = records.find('EndIndex') or records.find('ystorews:EndIndex', namespaces)
                        if end_index is not None and end_index.text:
                            response["pagination"]["end_index"] = int(end_index.text)
                            
                        total_records = records.find('TotalRecordsCount') or records.find('ystorews:TotalRecordsCount', namespaces)
                        if total_records is not None and total_records.text:
                            response["pagination"]["total_records"] = int(total_records.text)
            
            return response
            
        except ET.ParseError as e:
            return {
                "status": "error",
                "errors": [{"code": "PARSE_ERROR", "message": str(e)}]
            }
        except Exception as e:
            return {
                "status": "error", 
                "errors": [{"code": "PARSING_ERROR", "message": f"Error parsing response: {str(e)}"}]
            }
