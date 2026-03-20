"""
Agmarknet Direct Scraper
========================
agmarknet.gov.in se seedha data fetch karta hai — koi API key nahi chahiye.

Kaise kaam karta hai:
1. Pehle main page se ASP.NET session tokens leta hai (__VIEWSTATE etc.)
2. Form submit karke state + commodity filter karta hai
3. HTML table parse karke prices nikalata hai
4. data.gov.in fail ho toh yeh backup hai
"""

import httpx
import asyncio
from bs4 import BeautifulSoup
from datetime import date, datetime
from typing import Optional
import re


# ── CONSTANTS ─────────────────────────────────────────────────────────
AGMARKNET_URL  = "https://agmarknet.gov.in/SearchCmmMkt.aspx"
AGMARKNET_BASE = "https://agmarknet.gov.in"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-IN,en;q=0.9,hi;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

# Agmarknet state codes
STATE_CODES = {
    "Uttar Pradesh": "UP",
    "Madhya Pradesh": "MP",
    "Rajasthan": "RJ",
    "Punjab": "PB",
    "Haryana": "HR",
    "Bihar": "BR",
    "Maharashtra": "MH",
    "Gujarat": "GJ",
}

# Agmarknet commodity codes (from their dropdown)
COMMODITY_CODES = {
    "wheat":   "Wheat",
    "maize":   "Maize",
    "chana":   "Gram",
    "sarso":   "Mustard",
    "tomato":  "Tomato",
    "onion":   "Onion",
    "potato":  "Potato",
    "moong":   "Moong(Green Gram)",
    "urad":    "Black Gram (Urd Beans)(Whole)",
    "rice":    "Rice",
    "soybean": "Soyabean",
    "cotton":  "Cotton",
    "bajra":   "Bajra(Pearl Millet/Cumbu)",
    "jowar":   "Jowar(Sorghum)",
}


# ── MAIN SCRAPER CLASS ─────────────────────────────────────────────────
class AgmarknetScraper:

    def __init__(self):
        self._session_data = {}   # cache ASP.NET tokens
        self._last_fetch   = {}   # cache scraped results

    async def _get_tokens(self, client: httpx.AsyncClient) -> dict:
        """Step 1: GET the page → extract hidden ASP.NET form tokens"""
        try:
            resp = await client.get(AGMARKNET_URL, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            tokens = {}
            for field in ["__VIEWSTATE", "__VIEWSTATEGENERATOR", "__EVENTVALIDATION"]:
                el = soup.find("input", {"name": field})
                if el:
                    tokens[field] = el.get("value", "")

            return tokens
        except Exception as e:
            print(f"[Agmarknet] Token fetch failed: {e}")
            return {}

    async def _post_search(
        self,
        client: httpx.AsyncClient,
        tokens: dict,
        commodity: str,
        state: str,
        fetch_date: str
    ) -> Optional[str]:
        """Step 2: POST the search form with filters"""
        # Agmarknet date format: DD-Mon-YYYY e.g. 20-Mar-2026
        try:
            d = datetime.strptime(fetch_date, "%d/%m/%Y")
            agmark_date = d.strftime("%d-%b-%Y")
        except:
            agmark_date = datetime.now().strftime("%d-%b-%Y")

        form_data = {
            "__VIEWSTATE":           tokens.get("__VIEWSTATE", ""),
            "__VIEWSTATEGENERATOR":  tokens.get("__VIEWSTATEGENERATOR", ""),
            "__EVENTVALIDATION":     tokens.get("__EVENTVALIDATION", ""),
            "__EVENTTARGET":         "",
            "__EVENTARGUMENT":       "",
            "ctl00$MainContent$ddlCommodity": commodity,
            "ctl00$MainContent$ddlState":     state,
            "ctl00$MainContent$ddlDistrict":  "0",
            "ctl00$MainContent$ddlMarket":    "0",
            "ctl00$MainContent$txtDate":      agmark_date,
            "ctl00$MainContent$btnGo":        "Submit",
        }

        try:
            resp = await client.post(
                AGMARKNET_URL,
                data=form_data,
                headers={**HEADERS, "Content-Type": "application/x-www-form-urlencoded",
                         "Referer": AGMARKNET_URL},
                timeout=20,
                follow_redirects=True
            )
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            print(f"[Agmarknet] Search POST failed: {e}")
            return None

    def _parse_table(self, html: str, district_filter: str = "") -> list:
        """Step 3: Parse the results HTML table"""
        soup = BeautifulSoup(html, "html.parser")
        results = []

        # Agmarknet results table has id="ctl00_MainContent_gridRecords"
        table = soup.find("table", {"id": "ctl00_MainContent_gridRecords"})
        if not table:
            # Try any data table
            tables = soup.find_all("table", class_=re.compile(r"table|grid", re.I))
            table = tables[-1] if tables else None

        if not table:
            return results

        rows = table.find_all("tr")
        for row in rows[1:]:  # skip header
            cols = [td.get_text(strip=True) for td in row.find_all("td")]
            if len(cols) < 7:
                continue

            # Agmarknet columns:
            # State | District | Market | Commodity | Variety | Grade | Min | Max | Modal | Date
            try:
                record = {
                    "state":       cols[0] if len(cols) > 0 else "",
                    "district":    cols[1] if len(cols) > 1 else "",
                    "market":      cols[2] if len(cols) > 2 else "",
                    "commodity":   cols[3] if len(cols) > 3 else "",
                    "variety":     cols[4] if len(cols) > 4 else "",
                    "min_price":   float(cols[5].replace(",", "")) if len(cols) > 5 and cols[5] else 0,
                    "max_price":   float(cols[6].replace(",", "")) if len(cols) > 6 and cols[6] else 0,
                    "modal_price": float(cols[7].replace(",", "")) if len(cols) > 7 and cols[7] else 0,
                    "date":        cols[8] if len(cols) > 8 else "",
                    "source":      "agmarknet_scrape",
                }

                # Filter by district if specified
                if district_filter:
                    if district_filter.lower() not in record["district"].lower():
                        continue

                # Only keep valid prices
                if record["modal_price"] > 0:
                    results.append(record)

            except (ValueError, IndexError):
                continue

        return results

    async def fetch(
        self,
        commodity_key: str,
        state: str = "Uttar Pradesh",
        district: str = "",
        fetch_date: str = ""
    ) -> list:
        """
        Main method — fetch prices for a commodity.
        Returns list of price records.
        """
        if not fetch_date:
            fetch_date = date.today().strftime("%d/%m/%Y")

        commodity_name = COMMODITY_CODES.get(commodity_key)
        if not commodity_name:
            print(f"[Agmarknet] Unknown crop: {commodity_key}")
            return []

        state_code = STATE_CODES.get(state, "UP")

        # Cache key
        cache_key = f"{commodity_key}:{state}:{fetch_date}"
        if cache_key in self._last_fetch:
            print(f"[Agmarknet] Cache hit: {cache_key}")
            return self._last_fetch[cache_key]

        print(f"[Agmarknet] Fetching {commodity_name} in {state}...")

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(30.0),
            follow_redirects=True
        ) as client:
            # Get session tokens
            tokens = await self._get_tokens(client)
            if not tokens:
                print("[Agmarknet] Could not get form tokens")
                return []

            # Post search
            html = await self._post_search(
                client, tokens, commodity_name, state_code, fetch_date
            )
            if not html:
                return []

            # Parse results
            results = self._parse_table(html, district)

        print(f"[Agmarknet] Got {len(results)} records for {commodity_name}")

        # Cache it
        self._last_fetch[cache_key] = results
        return results


# ── SINGLETON ──────────────────────────────────────────────────────────
_scraper = AgmarknetScraper()


async def scrape_agmarknet(
    commodity_key: str,
    state: str = "Uttar Pradesh",
    district: str = "",
    fetch_date: str = ""
) -> list:
    """Public function — call this from agmarknet.py"""
    return await _scraper.fetch(commodity_key, state, district, fetch_date)


# ── TEST ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    async def test():
        print("Testing Agmarknet scraper...")
        results = await scrape_agmarknet("wheat", "Uttar Pradesh", "Banda")
        if results:
            print(f"\n✅ Got {len(results)} records:")
            for r in results[:3]:
                print(f"  {r['market']} ({r['district']}): ₹{r['modal_price']}/qtl")
        else:
            print("❌ No data (check internet connection)")

    asyncio.run(test())
