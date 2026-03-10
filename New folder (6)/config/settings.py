import os

try:
    from dotenv import load_dotenv
    # Load environment variables from .env file if available
    load_dotenv()
except ImportError:
    # On some platforms (like Streamlit Cloud), dotenv might not be needed
    # if variables are provided via secrets/env
    pass

# Groq Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.1-8b-instant"

# Monday.com Configuration
MONDAY_API_KEY = os.getenv("MONDAY_API_KEY")
MONDAY_API_URL = "https://api.monday.com/v2"

# Monday.com Board IDs (set via env or fallback to discovered values)
MONDAY_WORK_ORDERS_BOARD_ID = os.getenv("MONDAY_WORK_ORDERS_BOARD_ID", "5027111444")
MONDAY_DEALS_BOARD_ID = os.getenv("MONDAY_DEALS_BOARD_ID", "")  # No Deals board on Monday.com yet

# Monday.com Column ID → Meaningful Name Mapping
# The Work Orders board uses generic column titles (Text, Text 1, Date, etc.)
# This maps the unique column IDs to descriptive names matching our CSV schema.
WORK_ORDERS_COLUMN_MAP = {
    "text_mm1a2ep7":  "Customer Name Code",
    "color_mm1awz4h": "Execution Status",
    "dropdown_mm1apndp": "Sector",
    "date_mm1awztd":  "Collection Date",
    "text_mm1atqaf":  "BD/KAM Personnel code",
    "date_mm1ac3fe":  "Probable Start Date",
    "date_mm1aj1cn":  "Probable End Date",
    "text_mm1a51fb":  "Document Type",
    "date_mm1ajpt7":  "Date of PO/LOI",
    "text_mm1a5hkm":  "Last executed month of recurring project",
    "text_mm1a8hht":  "Serial #",
    "text_mm1ajjbz":  "Type of Work",
    "date_mm1aveag":  "Last invoice date",
    "text_mm1a2fc7":  "Nature of Work",
}

# Data Fallback Configuration
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
DEALS_CSV = os.path.join(DATA_DIR, "Deal_funnel_Data.csv")
WORK_ORDERS_CSV = os.path.join(DATA_DIR, "Work_Order_Tracker_Data.csv")
