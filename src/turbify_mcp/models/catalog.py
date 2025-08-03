from dataclasses import dataclass, field
from typing import Optional

__NAMESPACE__ = "urn:yahoo:sbs:ystorews"


@dataclass
class AttributeListType:
    attribute: list[str] = field(
        default_factory=list,
        metadata={
            "name": "Attribute",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 20,
        },
    )


@dataclass
class CriteriaType:
    table_id: Optional[str] = field(
        default=None,
        metadata={
            "name": "TableId",
            "type": "Element",
            "namespace": "",
            "pattern": r"[a-zA-Z0-9-]+",
        },
    )
    attribute: Optional[str] = field(
        default=None,
        metadata={
            "name": "Attribute",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )
    operator: Optional[str] = field(
        default=None,
        metadata={
            "name": "Operator",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"lt|gt|eq|cn",
        },
    )
    value: Optional[str] = field(
        default=None,
        metadata={
            "name": "Value",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )


@dataclass
class CustomDataType:
    name: Optional[str] = field(
        default=None,
        metadata={
            "name": "Name",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r'[a-zA-Z0-9@\s\'!#$%"<>()*+,./:;?_{|}-]+',
        },
    )
    value: Optional[str] = field(
        default=None,
        metadata={
            "name": "Value",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )


@dataclass
class ItemCodeOptionType:
    name: Optional[str] = field(
        default=None,
        metadata={
            "name": "Name",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    value: Optional[str] = field(
        default=None,
        metadata={
            "name": "Value",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )


@dataclass
class ItemIdlistType:
    class Meta:
        name = "ItemIDListType"

    id: list[str] = field(
        default_factory=list,
        metadata={
            "name": "ID",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 100,
            "pattern": r"[a-zA-Z0-9-]+",
        },
    )


@dataclass
class ItemQueryType:
    id: Optional[str] = field(
        default=None,
        metadata={
            "name": "ID",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"[a-zA-Z0-9-]+",
        },
    )


@dataclass
class MessageType:
    code: Optional[str] = field(
        default=None,
        metadata={
            "name": "Code",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )
    message: Optional[str] = field(
        default=None,
        metadata={
            "name": "Message",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )


@dataclass
class RecordsType:
    start_index: Optional[str] = field(
        default=None,
        metadata={
            "name": "StartIndex",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"[0-9]+",
        },
    )
    end_index: Optional[str] = field(
        default=None,
        metadata={
            "name": "EndIndex",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"[0-9]+",
        },
    )
    total_records_count: Optional[str] = field(
        default=None,
        metadata={
            "name": "TotalRecordsCount",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"[0-9]+",
        },
    )


@dataclass
class SecurityHeaderType:
    partner_store_contract_token: Optional[str] = field(
        default=None,
        metadata={
            "name": "PartnerStoreContractToken",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )


@dataclass
class SimpleSearchType:
    start_index: Optional[str] = field(
        default=None,
        metadata={
            "name": "StartIndex",
            "type": "Element",
            "namespace": "",
            "pattern": r"[0-9]+",
        },
    )
    end_index: Optional[str] = field(
        default=None,
        metadata={
            "name": "EndIndex",
            "type": "Element",
            "namespace": "",
            "pattern": r"[0-9]+",
        },
    )
    keyword: Optional[str] = field(
        default=None,
        metadata={
            "name": "Keyword",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    table_id: Optional[str] = field(
        default=None,
        metadata={
            "name": "TableId",
            "type": "Element",
            "namespace": "",
            "pattern": r"[a-zA-Z0-9-]+",
        },
    )


@dataclass
class ValueListType:
    value: list[str] = field(
        default_factory=list,
        metadata={
            "name": "Value",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 50,
        },
    )


@dataclass
class CriteriaListType:
    criteria: list[CriteriaType] = field(
        default_factory=list,
        metadata={
            "name": "Criteria",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 5,
        },
    )


@dataclass
class ErrorResourceListType:
    error: list[MessageType] = field(
        default_factory=list,
        metadata={
            "name": "Error",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 20,
        },
    )


@dataclass
class InfoResourceListType:
    info: list[MessageType] = field(
        default_factory=list,
        metadata={
            "name": "Info",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 20,
        },
    )


@dataclass
class ItemCodeListType:
    value: Optional[str] = field(
        default=None,
        metadata={
            "name": "Value",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )
    item_code_option: list[ItemCodeOptionType] = field(
        default_factory=list,
        metadata={
            "name": "ItemCodeOption",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 50,
        },
    )


@dataclass
class ItemQueryListType:
    item_idlist: Optional[ItemIdlistType] = field(
        default=None,
        metadata={
            "name": "ItemIDList",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )
    attributes_type: Optional[str] = field(
        default=None,
        metadata={
            "name": "AttributesType",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"mandatory|store|shopping|custom|all",
        },
    )


@dataclass
class OptionType:
    name: Optional[str] = field(
        default=None,
        metadata={
            "name": "Name",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r'[a-zA-Z0-9@\s\'!#$%"<>()*+,./:;?_{|}-]+',
        },
    )
    value_list: Optional[ValueListType] = field(
        default=None,
        metadata={
            "name": "ValueList",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )


@dataclass
class WarningResourceListType:
    warning: list[MessageType] = field(
        default_factory=list,
        metadata={
            "name": "Warning",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 20,
        },
    )


@dataclass
class CodeType:
    value: Optional[str] = field(
        default=None,
        metadata={
            "name": "Value",
            "type": "Element",
            "namespace": "",
        },
    )
    item_code_list: list[ItemCodeListType] = field(
        default_factory=list,
        metadata={
            "name": "ItemCodeList",
            "type": "Element",
            "namespace": "",
            "max_occurs": 50,
        },
    )


@dataclass
class FilterType:
    match: Optional[str] = field(
        default=None,
        metadata={
            "name": "Match",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"any|all",
        },
    )
    criteria_list: Optional[CriteriaListType] = field(
        default=None,
        metadata={
            "name": "CriteriaList",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )


@dataclass
class OptionListType:
    option: list[OptionType] = field(
        default_factory=list,
        metadata={
            "name": "Option",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 50,
        },
    )


@dataclass
class AdvancedSearchType:
    start_index: Optional[str] = field(
        default=None,
        metadata={
            "name": "StartIndex",
            "type": "Element",
            "namespace": "",
            "pattern": r"[0-9]+",
        },
    )
    end_index: Optional[str] = field(
        default=None,
        metadata={
            "name": "EndIndex",
            "type": "Element",
            "namespace": "",
            "pattern": r"[0-9]+",
        },
    )
    filter: Optional[FilterType] = field(
        default=None,
        metadata={
            "name": "Filter",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )


@dataclass
class ItemType:
    id: Optional[str] = field(
        default=None,
        metadata={
            "name": "ID",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"[a-zA-Z0-9-]+",
        },
    )
    name: Optional[str] = field(
        default=None,
        metadata={
            "name": "Name",
            "type": "Element",
            "namespace": "",
        },
    )
    code: Optional[CodeType] = field(
        default=None,
        metadata={
            "name": "Code",
            "type": "Element",
            "namespace": "",
        },
    )
    price: Optional[str] = field(
        default=None,
        metadata={
            "name": "Price",
            "type": "Element",
            "namespace": "",
            "pattern": r"[0-9]+(\.[0-9]{1,2})?(\s[0-9]+\s[0-9]+(\.[0-9]{1,2})?)*",
        },
    )
    sale_price: Optional[str] = field(
        default=None,
        metadata={
            "name": "SalePrice",
            "type": "Element",
            "namespace": "",
            "pattern": r"([0-9]+(\.[0-9]{1,2})?(\s[0-9]+\s[0-9]+(\.[0-9]{1,2})?)*|[0-9]+(.[0-9]{1,2})?%?$|NIL)",
        },
    )
    ship_weight: Optional[str] = field(
        default=None,
        metadata={
            "name": "ShipWeight",
            "type": "Element",
            "namespace": "",
            "pattern": r"[0-9]+(.[0-9]{1,2})?",
        },
    )
    orderable: Optional[str] = field(
        default=None,
        metadata={
            "name": "Orderable",
            "type": "Element",
            "namespace": "",
            "pattern": r"(yes|no|Yes|No|YES|NO)",
        },
    )
    taxable: Optional[str] = field(
        default=None,
        metadata={
            "name": "Taxable",
            "type": "Element",
            "namespace": "",
            "pattern": r"(yes|no|Yes|No|YES|NO)",
        },
    )
    gift_cert: Optional[str] = field(
        default=None,
        metadata={
            "name": "GiftCert",
            "type": "Element",
            "namespace": "",
            "pattern": r"(yes|no|Yes|No|YES|NO)",
        },
    )
    option_list: Optional[OptionListType] = field(
        default=None,
        metadata={
            "name": "OptionList",
            "type": "Element",
            "namespace": "",
        },
    )
    headline: Optional[str] = field(
        default=None,
        metadata={
            "name": "Headline",
            "type": "Element",
            "namespace": "",
        },
    )
    caption: Optional[str] = field(
        default=None,
        metadata={
            "name": "Caption",
            "type": "Element",
            "namespace": "",
        },
    )
    abstract: Optional[str] = field(
        default=None,
        metadata={
            "name": "Abstract",
            "type": "Element",
            "namespace": "",
        },
    )
    label: Optional[str] = field(
        default=None,
        metadata={
            "name": "Label",
            "type": "Element",
            "namespace": "",
        },
    )
    need_bill: Optional[str] = field(
        default=None,
        metadata={
            "name": "NeedBill",
            "type": "Element",
            "namespace": "",
            "pattern": r"(yes|no|Yes|No|YES|NO)",
        },
    )
    need_payment: Optional[str] = field(
        default=None,
        metadata={
            "name": "NeedPayment",
            "type": "Element",
            "namespace": "",
            "pattern": r"(yes|no|Yes|No|YES|NO)",
        },
    )
    need_ship: Optional[str] = field(
        default=None,
        metadata={
            "name": "NeedShip",
            "type": "Element",
            "namespace": "",
            "pattern": r"(yes|no|Yes|No|YES|NO)",
        },
    )
    availability: Optional[str] = field(
        default=None,
        metadata={
            "name": "Availability",
            "type": "Element",
            "namespace": "",
            "pattern": r"SAME_DAY|NEXT_DAY|2_3_DAY|3_4_DAY|5_7_DAY|1_2_WEEKS|2_3_WEEKS|4_6_WEEKS|6_8_WEEKS|CONTACT_US|IN_STOCK|AVAILABLE|OUT_OF_STOCK|PRE_ORDER",
        },
    )
    personalization_charge: Optional[str] = field(
        default=None,
        metadata={
            "name": "PersonalizationCharge",
            "type": "Element",
            "namespace": "",
            "pattern": r"[0-9]+(.[0-9]{1,2})?",
        },
    )
    product_url: Optional[str] = field(
        default=None,
        metadata={
            "name": "ProductURL",
            "type": "Element",
            "namespace": "",
            "pattern": r"http(s)?://[a-z0-9-]+(\.[a-z0-9-]+)*(:[0-9]+)?(/.*)?",
        },
    )
    manufacturer: Optional[str] = field(
        default=None,
        metadata={
            "name": "Manufacturer",
            "type": "Element",
            "namespace": "",
        },
    )
    brand: Optional[str] = field(
        default=None,
        metadata={
            "name": "Brand",
            "type": "Element",
            "namespace": "",
        },
    )
    gender: Optional[str] = field(
        default=None,
        metadata={
            "name": "Gender",
            "type": "Element",
            "namespace": "",
            "pattern": r"men|women|unisex",
        },
    )
    inyshopping: Optional[str] = field(
        default=None,
        metadata={
            "name": "Inyshopping",
            "type": "Element",
            "namespace": "",
            "pattern": r"(yes|no|Yes|No|YES|NO)",
        },
    )
    upc: Optional[str] = field(
        default=None,
        metadata={
            "name": "Upc",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9@\'!@#$%&"<>()*+,./:;?_{|}-]+',
        },
    )
    manufacturer_part_number: Optional[str] = field(
        default=None,
        metadata={
            "name": "ManufacturerPartNumber",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    model_number: Optional[str] = field(
        default=None,
        metadata={
            "name": "ModelNumber",
            "type": "Element",
            "namespace": "",
        },
    )
    isbn: Optional[str] = field(
        default=None,
        metadata={
            "name": "ISBN",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9@\'!@#$%&"<>()*+,./:;?_{|}-]+',
        },
    )
    merchant_category: Optional[str] = field(
        default=None,
        metadata={
            "name": "MerchantCategory",
            "type": "Element",
            "namespace": "",
        },
    )
    classification: Optional[str] = field(
        default=None,
        metadata={
            "name": "Classification",
            "type": "Element",
            "namespace": "",
            "pattern": r"new|overstock|damaged|returned|refurbished|open\sbox|liquidation|used",
        },
    )
    condition: Optional[str] = field(
        default=None,
        metadata={
            "name": "Condition",
            "type": "Element",
            "namespace": "",
            "pattern": r"New|Like\snew|Very\sgood|Good|Acceptable|Refurbished|Used",
        },
    )
    color: Optional[str] = field(
        default=None,
        metadata={
            "name": "Color",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    size: Optional[str] = field(
        default=None,
        metadata={
            "name": "Size",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    msrp: Optional[str] = field(
        default=None,
        metadata={
            "name": "Msrp",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    age_group: Optional[str] = field(
        default=None,
        metadata={
            "name": "AgeGroup",
            "type": "Element",
            "namespace": "",
            "pattern": r"infant|toddler|child|pre-teen|teen|adult",
        },
    )
    age_range: Optional[str] = field(
        default=None,
        metadata={
            "name": "AgeRange",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    medium: Optional[str] = field(
        default=None,
        metadata={
            "name": "Medium",
            "type": "Element",
            "namespace": "",
            "pattern": r"CD|Casette|MiniDisc|LPd|EP|45|VHS|Beta|8mm|Laser\sDisc|DVD|VCD",
        },
    )
    promo_text: Optional[str] = field(
        default=None,
        metadata={
            "name": "PromoText",
            "type": "Element",
            "namespace": "",
        },
    )
    style_number: Optional[str] = field(
        default=None,
        metadata={
            "name": "StyleNumber",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    style: Optional[str] = field(
        default=None,
        metadata={
            "name": "Style",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    ypath: Optional[str] = field(
        default=None,
        metadata={
            "name": "Ypath",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    yahoo_shopping_category: Optional[str] = field(
        default=None,
        metadata={
            "name": "YahooShoppingCategory",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9.+-@()\s&><"]+',
        },
    )
    ean: Optional[str] = field(
        default=None,
        metadata={
            "name": "EAN",
            "type": "Element",
            "namespace": "",
            "pattern": r'[a-zA-Z0-9@\'!@#$%&"<>()*+,./:;?_{|}-]+',
        },
    )
    custom_data: list[CustomDataType] = field(
        default_factory=list,
        metadata={
            "name": "CustomData",
            "type": "Element",
            "namespace": "",
            "max_occurs": 100,
        },
    )
    table_id: Optional[str] = field(
        default=None,
        metadata={
            "name": "TableId",
            "type": "Element",
            "namespace": "",
            "pattern": r"[a-zA-Z0-9-]+",
        },
    )


@dataclass
class CatalogQueryType:
    simple_search: Optional[SimpleSearchType] = field(
        default=None,
        metadata={
            "name": "SimpleSearch",
            "type": "Element",
            "namespace": "",
        },
    )
    advanced_search: Optional[AdvancedSearchType] = field(
        default=None,
        metadata={
            "name": "AdvancedSearch",
            "type": "Element",
            "namespace": "",
        },
    )
    item_query_list: Optional[ItemQueryListType] = field(
        default=None,
        metadata={
            "name": "ItemQueryList",
            "type": "Element",
            "namespace": "",
        },
    )


@dataclass
class ItemListType:
    item: list[ItemType] = field(
        default_factory=list,
        metadata={
            "name": "Item",
            "type": "Element",
            "namespace": "",
            "min_occurs": 1,
            "max_occurs": 100,
        },
    )


@dataclass
class CatalogType:
    item_list: Optional[ItemListType] = field(
        default=None,
        metadata={
            "name": "ItemList",
            "type": "Element",
            "namespace": "",
        },
    )
    item_idlist: Optional[ItemIdlistType] = field(
        default=None,
        metadata={
            "name": "ItemIDList",
            "type": "Element",
            "namespace": "",
        },
    )
    records: Optional[RecordsType] = field(
        default=None,
        metadata={
            "name": "Records",
            "type": "Element",
            "namespace": "",
        },
    )


@dataclass
class RequestResourceListType:
    catalog: Optional[CatalogType] = field(
        default=None,
        metadata={
            "name": "Catalog",
            "type": "Element",
            "namespace": "",
        },
    )
    catalog_query: Optional[CatalogQueryType] = field(
        default=None,
        metadata={
            "name": "CatalogQuery",
            "type": "Element",
            "namespace": "",
        },
    )


@dataclass
class ResponseResourceListType:
    catalog: Optional[CatalogType] = field(
        default=None,
        metadata={
            "name": "Catalog",
            "type": "Element",
            "namespace": "",
        },
    )


@dataclass
class YstorewsRequestType:
    class Meta:
        name = "ystorewsRequestType"

    version: Optional[str] = field(
        default=None,
        metadata={
            "name": "Version",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"1.0",
        },
    )
    store_id: Optional[str] = field(
        default=None,
        metadata={
            "name": "StoreID",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"[a-zA-Z0-9-]+",
        },
    )
    security_header: Optional[SecurityHeaderType] = field(
        default=None,
        metadata={
            "name": "SecurityHeader",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )
    verb: Optional[str] = field(
        default=None,
        metadata={
            "name": "Verb",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"create|update|delete|get",
        },
    )
    resource_list: Optional[RequestResourceListType] = field(
        default=None,
        metadata={
            "name": "ResourceList",
            "type": "Element",
            "namespace": "",
            "required": True,
        },
    )


@dataclass
class YstorewsResponseType:
    class Meta:
        name = "ystorewsResponseType"

    version: Optional[str] = field(
        default=None,
        metadata={
            "name": "Version",
            "type": "Element",
            "namespace": "",
            "required": True,
            "pattern": r"1.0",
        },
    )
    request_id: Optional[str] = field(
        default=None,
        metadata={
            "name": "RequestID",
            "type": "Element",
            "namespace": "",
        },
    )
    response_resource_list: Optional[ResponseResourceListType] = field(
        default=None,
        metadata={
            "name": "ResponseResourceList",
            "type": "Element",
            "namespace": "",
        },
    )
    error_messages: Optional[ErrorResourceListType] = field(
        default=None,
        metadata={
            "name": "ErrorMessages",
            "type": "Element",
            "namespace": "",
        },
    )
    warning_messages: Optional[WarningResourceListType] = field(
        default=None,
        metadata={
            "name": "WarningMessages",
            "type": "Element",
            "namespace": "",
        },
    )
    info_messages: Optional[InfoResourceListType] = field(
        default=None,
        metadata={
            "name": "InfoMessages",
            "type": "Element",
            "namespace": "",
        },
    )
    contract_expires_in_secs: Optional[str] = field(
        default=None,
        metadata={
            "name": "ContractExpiresInSecs",
            "type": "Element",
            "namespace": "",
        },
    )


@dataclass
class YstorewsRequest(YstorewsRequestType):
    class Meta:
        name = "ystorewsRequest"
        namespace = "urn:yahoo:sbs:ystorews"


@dataclass
class YstorewsResponse(YstorewsResponseType):
    class Meta:
        name = "ystorewsResponse"
        namespace = "urn:yahoo:sbs:ystorews"
