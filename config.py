"""
Configuration for Merchant Data Quality Assessment Application
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Application Configuration
APP_TITLE = "DoorDash Merchant Data Quality Assessment"
APP_ICON = "📊"
VERSION = "1.0.0"

# Paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "assessments.db"
TAXONOMY_FILE = DATA_DIR / "doordash_taxonomy.csv"
RESTRICTED_CATEGORIES_FILE = DATA_DIR / "restricted_categories.csv"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)

# Integration Types
INTEGRATION_TYPES = ["Flat-file", "API", "Provider"]

# Business Verticals
VERTICALS = [
    "Beauty",
    "Shoes",
    "Paint",
    "Convenience & Grocery (CnG)",
    "Pet Supplies",
    "Electronics",
    "Home & Garden",
    "Sporting Goods",
    "Other"
]

# Verticals that require Product Group and Variant
PRODUCT_GROUP_VERTICALS = ["Beauty", "Shoes", "Paint"]

# Validation Thresholds
COVERAGE_100_REQUIRED = ["MERCHANT_SUPPLIED_ITEM_ID", "CONSUMER_FACING_ITEM_NAME"]
COVERAGE_80_REQUIRED = [
    "UPC",
    "IMAGE_URL",
    "BRAND_NAME",
    "SIZE",
    "UNIT_OF_MEASUREMENT",
    "L1_CATEGORY"
]
VERTICAL_SPECIFIC_80 = ["PRODUCT_GROUP", "VARIANT"]  # For Beauty, Shoes, Paint

# DoorDash Field Definitions
DOORDASH_FIELDS = {
    "MERCHANT_SUPPLIED_ITEM_ID": {
        "display_name": "Merchant Supplied ID (MSID)",
        "required": True,
        "min_coverage": 100.0,
        "description": "Unique identifier for each product"
    },
    "CONSUMER_FACING_ITEM_NAME": {
        "display_name": "Item Name",
        "required": True,
        "min_coverage": 100.0,
        "description": "Customer-facing product name"
    },
    "UPC": {
        "display_name": "UPC",
        "required": True,
        "min_coverage": 80.0,
        "description": "Universal Product Code"
    },
    "IMAGE_URL": {
        "display_name": "Photo URL",
        "required": True,
        "min_coverage": 80.0,
        "description": "Primary product image URL"
    },
    "BRAND_NAME": {
        "display_name": "Brand",
        "required": True,
        "min_coverage": 80.0,
        "description": "Product brand name"
    },
    "SIZE": {
        "display_name": "Size",
        "required": True,
        "min_coverage": 80.0,
        "description": "Product size (e.g., 8, M, 0.13)"
    },
    "UNIT_OF_MEASUREMENT": {
        "display_name": "Unit of Measure",
        "required": True,
        "min_coverage": 80.0,
        "description": "Unit for size (oz, lb, ml, etc.)"
    },
    "L1_CATEGORY": {
        "display_name": "Category (L1)",
        "required": True,
        "min_coverage": 80.0,
        "description": "Product taxonomy category"
    },
    "IS_ALCOHOL": {
        "display_name": "Age-Restricted Items",
        "required": True,
        "min_coverage": None,
        "description": "Marks alcohol/CBD/THC items"
    },
    "PRODUCT_GROUP": {
        "display_name": "Product Group",
        "required": False,
        "min_coverage": 80.0,
        "description": "Groups product variants (Beauty/Shoes/Paint)",
        "vertical_specific": True
    },
    "VARIANT": {
        "display_name": "Variant",
        "required": False,
        "min_coverage": 80.0,
        "description": "Variant description (color, scent, etc.)",
        "vertical_specific": True
    },
    "ADDITIONAL_IMAGE_URLS": {
        "display_name": "Auxiliary Photo URLs",
        "required": False,
        "min_coverage": None,
        "description": "Additional product images"
    },
    "SHORT_DESCRIPTION": {
        "display_name": "Details",
        "required": False,
        "min_coverage": None,
        "description": "Product description"
    },
    "IS_WEIGHTED_ITEM": {
        "display_name": "Weighted Item Indicator",
        "required": False,
        "min_coverage": None,
        "description": "For CnG - indicates weighted items",
        "vertical_specific": True
    },
    "AVERAGE_WEIGHT_PER_EACH": {
        "display_name": "Average Weight",
        "required": False,
        "min_coverage": 100.0,
        "description": "For CnG weighted items",
        "vertical_specific": True
    },
    "PRICE_LOOKUP_CODE": {
        "display_name": "Price Look-Up Code (PLU)",
        "required": False,
        "min_coverage": 80.0,
        "description": "For CnG - 4-5 digit PLU code",
        "vertical_specific": True
    },
    "SNAP_ELIGIBLE": {
        "display_name": "SNAP Eligibility",
        "required": False,
        "min_coverage": None,
        "description": "For CnG - SNAP eligible items",
        "vertical_specific": True
    }
}

# Valid Units of Measurement
VALID_UNITS = [
    "oz", "ounces", "fl oz",
    "lb", "lbs", "pound", "pounds",
    "g", "gram", "grams",
    "kg", "kilogram", "kilograms",
    "ml", "milliliter", "milliliters",
    "l", "liter", "liters",
    "ct", "count",
    "each", "ea",
    "pack", "pk"
]

# Default values to flag (case-insensitive)
DEFAULT_VALUES = [
    "default",
    "default_brand",
    "default_upc",
    "default_size",
    "0000000",
    "00000000000",
    "n/a",
    "na",
    "none",
    "unknown"
]

# CSV Processing
MAX_PREVIEW_ROWS = 100
CHUNK_SIZE = 1000  # For large file processing

# URL Validation
CHECK_BROKEN_URLS = os.getenv("CHECK_BROKEN_URLS", "false").lower() == "true"
URL_CHECK_TIMEOUT = 5  # seconds
URL_CHECK_MAX_WORKERS = 10  # parallel threads

# Email Configuration
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
MANAGER_EMAIL = os.getenv("MANAGER_EMAIL", "")

# Enable/disable email notifications
EMAIL_NOTIFICATIONS_ENABLED = os.getenv("EMAIL_NOTIFICATIONS_ENABLED", "false").lower() == "true"
