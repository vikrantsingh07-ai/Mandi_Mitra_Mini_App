"""Prices API routes"""
from fastapi import APIRouter, Query
from agmarknet import get_prices_for_mandis
from config import CROPS, MOCK_BASE
from agmarknet import mock_price
from datetime import date

router = APIRouter()


@router.get("/")
async def get_prices(
    lat:    float = Query(..., description="Latitude"),
    lng:    float = Query(..., description="Longitude"),
    crops:  str   = Query(..., description="Comma-separated crop keys e.g. wheat,chana"),
    state:  str   = Query("Uttar Pradesh"),
    limit:  int   = Query(5, ge=1, le=10)
):
    """Main endpoint — prices for nearest mandis filtered by crops"""
    crop_list = [c.strip() for c in crops.split(",") if c.strip()]
    return await get_prices_for_mandis(lat, lng, crop_list, state, limit)


@router.get("/all-crops")
def all_crops_overview(
    lat: float = Query(...),
    lng: float = Query(...)
):
    """Return one representative price per crop (for the 'Sab Fasalen' tab)"""
    today = date.today().strftime("%d/%m/%Y")
    result = []
    for key, info in CROPS.items():
        p = mock_price(key, "main", today)
        result.append({
            "crop":        key,
            "hindi_name":  info["hi"],
            "icon":        info["icon"],
            "modal_price": p["modal_price"] if p else 0,
            "change_pct":  p["change_pct"]  if p else 0,
        })
    return {"crops": result}


@router.get("/crop/{crop_key}")
async def single_crop_detail(
    crop_key: str,
    lat: float = Query(...),
    lng: float = Query(...),
    state: str = Query("Uttar Pradesh")
):
    """All mandis for a single crop"""
    if crop_key not in CROPS:
        from fastapi import HTTPException
        raise HTTPException(404, f"Crop '{crop_key}' not found")
    return await get_prices_for_mandis(lat, lng, [crop_key], state, 10)
