"""Backend configuration"""

# Google Apps Script configuration
GOOGLE_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbz7CmUgos3WY8Vmn6IuL40mJlsGhCvJZWxubWq0LZu3d3TdHIytPs1C5XNcJPZgle7J/callback"
GOOGLE_SCRIPT_TOKEN = "ACHNxQyOmwaxeQDiwD17cTLoLFVz:1781861366670"

# Order configuration - Order number to SKU list mapping
ORDER_SKU_MAPPING = {
    "PO-20251130-00072": ["WL-PAS-ZSMPIN-30-30-1", "NUBKIKP10"],
    "PO-20251130-00073": ["NUBKIKP10", "GROOGKU10"],
    "PO-20251130-00074": ["GROSTRC10", "GROWAFB10"],
    "PO-20251130-00075": ["ENCBGBS30"],
    "PO-20251130-00076": ["FLW0013", "FLW0012"],
}

# Default order number
DEFAULT_ORDER_NUMBER = "PO-20251130-00072"
