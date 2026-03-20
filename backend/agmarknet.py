"""
Agmarknet API Service
- Fetches from data.gov.in
- Caches in SQLite
- Falls back to mock data if API fails
"""
import httpx
import math
import random
from datetime import date, datetime, timedelta
from database import get_conn
from config import DATA_GOV_API_KEY, DATA_GOV_BASE, CROPS, MOCK_BASE


# ── HAVERSINE ──────────────────────────────────────────────────────────
def haversine(lat1, lng1, lat2, lng2) -> float:
    R = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = (math.sin(d_lat / 2) ** 2
         + math.cos(math.radians(lat1))
         * math.cos(math.radians(lat2))
         * math.sin(d_lng / 2) ** 2)
    return round(R * 2 * math.asin(math.sqrt(a)), 1)


# ── NEAREST MANDIS ─────────────────────────────────────────────────────
def get_nearest_mandis(lat: float, lng: float, limit: int = 5) -> list:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM mandis").fetchall()
    conn.close()
    mandis = []
    for r in rows:
        dist = haversine(lat, lng, r["lat"], r["lng"])
        mandis.append({**dict(r), "distance_km": dist})
    mandis.sort(key=lambda x: x["distance_km"])
    return mandis[:limit]


# ── CACHE HELPERS ──────────────────────────────────────────────────────
def get_cached(mandi_id: str, crop_key: str, fetch_date: str):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM price_cache WHERE mandi_id=? AND commodity=? AND fetch_date=?",
        (mandi_id, crop_key, fetch_date)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def save_cache(mandi_id, crop_key, min_p, max_p, modal_p, fetch_date):
    conn = get_conn()
    conn.execute(
        """INSERT OR REPLACE INTO price_cache
           (mandi_id, commodity, min_price, max_price, modal_price, fetch_date)
           VALUES (?,?,?,?,?,?)""",
        (mandi_id, crop_key, min_p, max_p, modal_p, fetch_date)
    )
    conn.commit()
    conn.close()


# ── DATA.GOV.IN FETCHER ────────────────────────────────────────────────
async def fetch_api(state: str, commodity: str, fetch_date: str) -> list:
    """Fetch from data.gov.in Agmarknet API"""
    params = {
        "api-key": DATA_GOV_API_KEY,
        "format":  "json",
        "filters[State]":        state,
        "filters[Commodity]":    commodity,
        "filters[Arrival_Date]": fetch_date,
        "limit":  500,
        "offset": 0,
    }
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(DATA_GOV_BASE, params=params)
            if resp.status_code == 200:
                data = resp.json()
                return data.get("records", [])
    except Exception as e:
        print(f"[API ERROR] {e}")
    return []


# ── MOCK PRICE GENERATOR ───────────────────────────────────────────────
def mock_price(crop_key: str, mandi_id: str, fetch_date: str) -> dict:
    base = MOCK_BASE.get(crop_key)
    if not base:
        return None
    seed = hash(f"{mandi_id}{crop_key}{fetch_date}") % 1000
    random.seed(seed)
    variation = random.randint(-120, 120)
    # Yesterday comparison for trend
    random.seed(seed - 1)
    prev_variation = random.randint(-120, 120)
    modal = base["modal"] + variation
    prev_modal = base["modal"] + prev_variation
    change_pct = round(((modal - prev_modal) / prev_modal) * 100, 1)
    return {
        "min_price":   base["min"] + variation,
        "max_price":   base["max"] + variation,
        "modal_price": modal,
        "change_pct":  change_pct,
        "source":      "mock"
    }


# ── MAIN PRICE FETCHER ─────────────────────────────────────────────────
async def get_prices_for_mandis(
    lat: float,
    lng: float,
    crop_keys: list[str],
    state: str = "Uttar Pradesh",
    limit: int = 5
) -> dict:
    today = date.today().strftime("%d/%m/%Y")
    nearest = get_nearest_mandis(lat, lng, limit)

    result_mandis = []
    best = {"mandi": "", "crop": "", "crop_hi": "", "price": 0}

    for mandi in nearest:
        mandi_prices = []

        for crop_key in crop_keys:
            if crop_key not in CROPS:
                continue
            crop_info = CROPS[crop_key]

            # 1. Try cache
            cached = get_cached(mandi["id"], crop_key, today)
            if cached:
                price_data = {
                    "min_price":   cached["min_price"],
                    "max_price":   cached["max_price"],
                    "modal_price": cached["modal_price"],
                    "change_pct":  0,
                    "source":      "cache"
                }
            else:
                # 2. Try real API
                api_data = None
                for api_name in crop_info["api"]:
                    records = await fetch_api(state, api_name, today)
                    for rec in records:
                        if mandi["district"].lower() in rec.get("District", "").lower():
                            try:
                                min_p   = float(rec.get("Min_x0020_Price",   0) or 0)
                                max_p   = float(rec.get("Max_x0020_Price",   0) or 0)
                                modal_p = float(rec.get("Modal_x0020_Price", 0) or 0)
                                if modal_p > 0:
                                    save_cache(mandi["id"], crop_key, min_p, max_p, modal_p, today)
                                    api_data = {
                                        "min_price": min_p,
                                        "max_price": max_p,
                                        "modal_price": modal_p,
                                        "change_pct": 0,
                                        "source": "api"
                                    }
                                    break
                            except:
                                pass
                    if api_data:
                        break

                # 3. Agmarknet direct scraper (no API key needed)
                scrape_data = None
                if not api_data:
                    try:
                        from agmarknet_scraper import scrape_agmarknet
                        scraped = await scrape_agmarknet(
                            crop_key, state, mandi["district"], today
                        )
                        if scraped:
                            rec = scraped[0]
                            save_cache(mandi["id"], crop_key,
                                       rec["min_price"], rec["max_price"],
                                       rec["modal_price"], today)
                            scrape_data = {
                                "min_price":   rec["min_price"],
                                "max_price":   rec["max_price"],
                                "modal_price": rec["modal_price"],
                                "change_pct":  0,
                                "source":      "agmarknet_scrape"
                            }
                            print(f"[Scraper] {crop_key} @ {mandi['district']}: ₹{rec['modal_price']}")
                    except Exception as e:
                        print(f"[Scraper] {crop_key} failed: {e}")

                # 4. Final fallback: mock data
                price_data = api_data or scrape_data or mock_price(crop_key, mandi["id"], today)

            if price_data:
                if price_data["modal_price"] > best["price"]:
                    best = {
                        "mandi":    mandi["name_hi"],
                        "crop":     crop_key,
                        "crop_hi":  crop_info["hi"],
                        "price":    price_data["modal_price"]
                    }
                mandi_prices.append({
                    "crop":        crop_key,
                    "hindi_name":  crop_info["hi"],
                    "icon":        crop_info["icon"],
                    **price_data
                })

        if mandi_prices:
            result_mandis.append({
                "mandi_id":    mandi["id"],
                "mandi_name":  mandi["name_hi"],
                "district":    mandi["district"],
                "distance_km": mandi["distance_km"],
                "prices":      mandi_prices,
            })

    return {
        "date":        date.today().strftime("%d %B %Y"),
        "fetched_at":  datetime.now().isoformat(),
        "mandis":      result_mandis,
        "best_price":  best,
        "total_mandis": len(result_mandis),
        "data_source": "data.gov.in / Agmarknet"
    }
