"""
Central config — API keys, crop mappings, constants
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── API ────────────────────────────────────────────────────────────────
DATA_GOV_API_KEY = os.getenv(
    "DATA_GOV_API_KEY",
    "579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b"  # demo key
)
DATA_GOV_BASE = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
FRONTEND_URL       = os.getenv("FRONTEND_URL", "http://localhost:5500")

# ── CROP DEFINITIONS ───────────────────────────────────────────────────
CROPS = {
    "wheat":   {"hi": "गेहूँ",     "icon": "🌾", "api": ["Wheat", "Gehun"]},
    "maize":   {"hi": "मक्का",    "icon": "🌽", "api": ["Maize"]},
    "chana":   {"hi": "चना",      "icon": "🫘", "api": ["Gram", "Chana", "Bengal Gram(Whole)"]},
    "sarso":   {"hi": "सरसों",    "icon": "🌿", "api": ["Mustard", "Mustard Seed", "Rapeseed"]},
    "tomato":  {"hi": "टमाटर",   "icon": "🍅", "api": ["Tomato"]},
    "onion":   {"hi": "प्याज़",   "icon": "🧅", "api": ["Onion"]},
    "potato":  {"hi": "आलू",      "icon": "🥔", "api": ["Potato"]},
    "moong":   {"hi": "मूँग",     "icon": "🌙", "api": ["Moong", "Green Gram"]},
    "urad":    {"hi": "उड़द",     "icon": "🫛", "api": ["Urad", "Black Gram"]},
    "rice":    {"hi": "चावल",     "icon": "🍚", "api": ["Rice", "Paddy(Deshelled)"]},
    "soybean": {"hi": "सोयाबीन",  "icon": "🟡", "api": ["Soyabean", "Soybean"]},
    "cotton":  {"hi": "कपास",     "icon": "☁️", "api": ["Cotton", "Cotton(Lint)"]},
    "bajra":   {"hi": "बाजरा",    "icon": "🌵", "api": ["Bajra", "Pearl Millet"]},
    "jowar":   {"hi": "ज्वार",    "icon": "🌻", "api": ["Jowar", "Sorghum"]},
}

# ── MOCK BASE PRICES (₹/quintal) ──────────────────────────────────────
MOCK_BASE = {
    "wheat":   {"min": 2100, "max": 2250, "modal": 2150},
    "maize":   {"min": 1750, "max": 1900, "modal": 1820},
    "chana":   {"min": 5200, "max": 5600, "modal": 5400},
    "sarso":   {"min": 5500, "max": 6100, "modal": 5800},
    "tomato":  {"min": 1500, "max": 2500, "modal": 2100},
    "onion":   {"min": 1400, "max": 2200, "modal": 1850},
    "potato":  {"min":  900, "max": 1300, "modal": 1100},
    "moong":   {"min": 6800, "max": 7400, "modal": 7100},
    "urad":    {"min": 6200, "max": 6900, "modal": 6500},
    "rice":    {"min": 2000, "max": 2400, "modal": 2200},
    "soybean": {"min": 4000, "max": 4500, "modal": 4200},
    "cotton":  {"min": 6000, "max": 6800, "modal": 6400},
    "bajra":   {"min": 2000, "max": 2200, "modal": 2100},
    "jowar":   {"min": 2300, "max": 2600, "modal": 2450},
}
