"""Mandis API routes"""
from fastapi import APIRouter, Query
from database import get_conn
from agmarknet import haversine

router = APIRouter()


@router.get("/nearby")
def nearby_mandis(
    lat:    float = Query(...),
    lng:    float = Query(...),
    limit:  int   = Query(10, ge=1, le=50),
    radius: int   = Query(200)
):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM mandis").fetchall()
    conn.close()
    result = []
    for r in rows:
        dist = haversine(lat, lng, r["lat"], r["lng"])
        if dist <= radius:
            result.append({**dict(r), "distance_km": dist})
    result.sort(key=lambda x: x["distance_km"])
    return {"mandis": result[:limit], "total": len(result)}


@router.get("/all")
def all_mandis():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM mandis ORDER BY state, district").fetchall()
    conn.close()
    return {"mandis": [dict(r) for r in rows]}
