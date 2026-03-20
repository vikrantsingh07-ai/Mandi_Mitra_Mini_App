"""Users API routes — save/load farmer profiles"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import json
from database import get_conn

router = APIRouter()


class UserIn(BaseModel):
    telegram_id:    str
    name:           str
    lat:            float
    lng:            float
    district:       str
    district_label: str
    state:          Optional[str] = "Uttar Pradesh"
    crops:          list[str]
    alerts_on:      Optional[bool] = True
    alert_spike:    Optional[bool] = False
    alert_weekly:   Optional[bool] = False
    price_limit:    Optional[dict] = {}


@router.post("/")
def save_user(user: UserIn):
    conn = get_conn()
    conn.execute("""
        INSERT OR REPLACE INTO users
        (telegram_id, name, lat, lng, district, district_label, state,
         crops, alerts_on, alert_spike, alert_weekly, price_limit, last_active)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,datetime('now'))
    """, (
        user.telegram_id, user.name, user.lat, user.lng,
        user.district, user.district_label, user.state,
        json.dumps(user.crops, ensure_ascii=False),
        int(user.alerts_on), int(user.alert_spike), int(user.alert_weekly),
        json.dumps(user.price_limit)
    ))
    conn.commit()
    conn.close()
    return {"status": "saved", "message": f"नमस्ते {user.name} जी! प्रोफाइल सेव हो गई।"}


@router.get("/{telegram_id}")
def get_user(telegram_id: str):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM users WHERE telegram_id=?", (telegram_id,)
    ).fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "User not found")
    d = dict(row)
    d["crops"] = json.loads(d["crops"])
    d["price_limit"] = json.loads(d["price_limit"])
    return d


@router.patch("/{telegram_id}/crops")
def update_crops(telegram_id: str, crops: list[str]):
    conn = get_conn()
    conn.execute(
        "UPDATE users SET crops=?, last_active=datetime('now') WHERE telegram_id=?",
        (json.dumps(crops, ensure_ascii=False), telegram_id)
    )
    conn.commit()
    conn.close()
    return {"status": "updated"}


@router.patch("/{telegram_id}/alerts")
def update_alerts(telegram_id: str, alerts_on: bool, alert_spike: bool = False, alert_weekly: bool = False):
    conn = get_conn()
    conn.execute(
        "UPDATE users SET alerts_on=?, alert_spike=?, alert_weekly=? WHERE telegram_id=?",
        (int(alerts_on), int(alert_spike), int(alert_weekly), telegram_id)
    )
    conn.commit()
    conn.close()
    return {"status": "updated"}
