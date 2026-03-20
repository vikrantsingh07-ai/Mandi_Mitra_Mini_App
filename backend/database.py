"""
Database setup — SQLite with WAL mode for concurrency
"""
import sqlite3
import json
from pathlib import Path

DB_PATH = Path("mandi.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            telegram_id  TEXT PRIMARY KEY,
            name         TEXT NOT NULL,
            lat          REAL,
            lng          REAL,
            district     TEXT,
            district_label TEXT,
            state        TEXT DEFAULT 'Uttar Pradesh',
            crops        TEXT DEFAULT '[]',
            alerts_on    INTEGER DEFAULT 1,
            alert_spike  INTEGER DEFAULT 0,
            alert_weekly INTEGER DEFAULT 0,
            price_limit  TEXT DEFAULT '{}',
            created_at   TEXT DEFAULT (datetime('now')),
            last_active  TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS price_cache (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            mandi_id     TEXT NOT NULL,
            commodity    TEXT NOT NULL,
            min_price    REAL,
            max_price    REAL,
            modal_price  REAL,
            fetch_date   TEXT NOT NULL,
            fetched_at   TEXT DEFAULT (datetime('now')),
            UNIQUE(mandi_id, commodity, fetch_date)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS mandis (
            id       TEXT PRIMARY KEY,
            name     TEXT NOT NULL,
            name_hi  TEXT NOT NULL,
            district TEXT,
            state    TEXT,
            lat      REAL,
            lng      REAL
        )
    """)

    # Seed mandis table
    mandis = [
        ("banda","Banda","बाँदा","Banda","Uttar Pradesh",25.4769,80.3400),
        ("atarra","Atarra","अतर्रा","Banda","Uttar Pradesh",25.0413,80.5783),
        ("chitrakoot","Chitrakoot","चित्रकूट","Chitrakoot","Uttar Pradesh",25.1825,80.8933),
        ("mahoba","Mahoba","महोबा","Mahoba","Uttar Pradesh",25.2913,79.8734),
        ("hamirpur","Hamirpur","हमीरपुर","Hamirpur","Uttar Pradesh",25.9504,80.1461),
        ("lucknow","Lucknow","लखनऊ","Lucknow","Uttar Pradesh",26.8467,80.9462),
        ("mohanlalganj","Mohanlalganj","मोहनलालगंज","Lucknow","Uttar Pradesh",26.6904,80.9707),
        ("malihabad","Malihabad","मलिहाबाद","Lucknow","Uttar Pradesh",26.9231,80.7219),
        ("kanpur","Kanpur","कानपुर","Kanpur","Uttar Pradesh",26.4499,80.3319),
        ("unnao","Unnao","उन्नाव","Unnao","Uttar Pradesh",26.5461,80.4978),
        ("agra","Agra","आगरा","Agra","Uttar Pradesh",27.1767,78.0081),
        ("mathura","Mathura","मथुरा","Mathura","Uttar Pradesh",27.4924,77.6737),
        ("varanasi","Varanasi","वाराणसी","Varanasi","Uttar Pradesh",25.3176,82.9739),
        ("jaunpur","Jaunpur","जौनपुर","Jaunpur","Uttar Pradesh",25.7461,82.6836),
        ("jhansi","Jhansi","झाँसी","Jhansi","Uttar Pradesh",25.4484,78.5685),
        ("lalitpur","Lalitpur","ललितपुर","Lalitpur","Uttar Pradesh",24.6871,78.4154),
        ("gorakhpur","Gorakhpur","गोरखपुर","Gorakhpur","Uttar Pradesh",26.7606,83.3732),
        ("meerut","Meerut","मेरठ","Meerut","Uttar Pradesh",28.9845,77.7064),
        ("bareilly","Bareilly","बरेली","Bareilly","Uttar Pradesh",28.3670,79.4304),
        ("prayagraj","Prayagraj","प्रयागराज","Prayagraj","Uttar Pradesh",25.4358,81.8463),
        ("fatehpur","Fatehpur","फतेहपुर","Fatehpur","Uttar Pradesh",25.9319,80.8131),
        ("rae_bareli","Rae Bareli","रायबरेली","Rae Bareli","Uttar Pradesh",26.2309,81.2347),
        ("mirzapur","Mirzapur","मिर्ज़ापुर","Mirzapur","Uttar Pradesh",25.1449,82.5685),
        ("basti","Basti","बस्ती","Basti","Uttar Pradesh",26.8003,82.7303),
        ("etawah","Etawah","इटावा","Etawah","Uttar Pradesh",26.7704,79.0197),
    ]
    c.executemany(
        "INSERT OR IGNORE INTO mandis VALUES (?,?,?,?,?,?,?)", mandis
    )

    conn.commit()
    conn.close()
    print("✅ Database initialized")
