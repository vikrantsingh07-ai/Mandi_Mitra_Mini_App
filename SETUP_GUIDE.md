# 🌾 मंडी मित्र — पूरा Setup Guide

## Project Structure

```
mandi-mitra/
├── backend/
│   ├── main.py           ← FastAPI entry point
│   ├── database.py       ← SQLite setup
│   ├── config.py         ← API keys, crop data
│   ├── agmarknet.py      ← data.gov.in fetcher
│   ├── routes/
│   │   ├── prices.py     ← /prices endpoints
│   │   ├── users.py      ← /users endpoints
│   │   └── mandis.py     ← /mandis endpoints
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    └── index.html        ← Telegram Mini App (single file)
```

---

## STEP 1 — Python Install करें

```bash
# Python 3.11+ होना चाहिए — check करें
python --version

# अगर नहीं है तो install करें
# Windows: https://www.python.org/downloads/
# Mac: brew install python
# Ubuntu: sudo apt install python3.11
```

---

## STEP 2 — Backend Setup

```bash
# Project folder में जाएँ
cd mandi-mitra/backend

# Virtual environment बनाएँ
python -m venv venv

# Activate करें
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Dependencies install करें
pip install -r requirements.txt
```

---

## STEP 3 — .env File बनाएँ

```bash
# .env.example copy करें
cp .env.example .env

# .env file खोलें और keys डालें
notepad .env   # Windows
nano .env      # Mac/Linux
```

**.env file में यह डालें:**
```
DATA_GOV_API_KEY=your_key_here
TELEGRAM_BOT_TOKEN=your_token_here
FRONTEND_URL=http://localhost:5500
```

---

## STEP 4 — data.gov.in API Key लें (Free)

1. https://data.gov.in/user/register पर जाएँ
2. Register करें (Name, Email, Phone)
3. Email verify करें
4. Login → My Account → API Keys
5. "Create API Key" पर click करें
6. Key copy करें → .env में paste करें

**Test करें:**
```
https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?api-key=YOUR_KEY&format=json&filters[State]=Uttar Pradesh&filters[Commodity]=Wheat&limit=5
```
Browser में खोलें — JSON data दिखे तो key सही है ✅

---

## STEP 5 — Backend चलाएँ

```bash
# backend/ folder में होने पर:
python main.py

# या:
uvicorn main:app --reload --port 8000
```

**Browser में check करें:**
- http://localhost:8000 → `{"status": "ok"}`
- http://localhost:8000/docs → Swagger UI (सब endpoints)
- http://localhost:8000/health → `{"status": "healthy"}`

**Prices test करें:**
```
http://localhost:8000/prices/?lat=25.47&lng=80.34&crops=wheat,chana,sarso
```

---

## STEP 6 — Frontend चलाएँ

### Option A — VS Code Live Server (सबसे आसान)
1. VS Code में "Live Server" extension install करें
2. `frontend/index.html` खोलें
3. नीचे "Go Live" click करें
4. Browser में http://localhost:5500 खुलेगा

### Option B — Python simple server
```bash
cd frontend
python -m http.server 5500
# http://localhost:5500 खोलें
```

**Note:** `frontend/index.html` में line ढूँढें:
```javascript
const BACKEND = window.location.hostname === 'localhost'
  ? 'http://localhost:8000'
  : 'https://YOUR-RAILWAY-URL.railway.app';
```
Local testing के लिए ऐसे ही रहने दें।

---

## STEP 7 — Telegram Bot बनाएँ

1. Telegram खोलें → @BotFather search करें
2. `/newbot` भेजें
3. Name: `मंडी मित्र`
4. Username: `MandiMitraBot` (unique होना चाहिए)
5. Token copy करें → .env में `TELEGRAM_BOT_TOKEN=` के बाद paste करें
6. `/newapp` भेजें @BotFather को
7. Bot select करें → App title: "मंडी मित्र"
8. Web App URL: (deploy के बाद डालेंगे)

---

## STEP 8 — Railway पर Deploy (Backend)

```bash
# Railway CLI install करें
npm install -g @railway/cli

# Login करें
railway login

# backend/ folder में:
cd mandi-mitra/backend
railway init
# Project name: mandi-mitra-backend

# Deploy करें
railway up
```

**Railway Dashboard पर Environment Variables set करें:**
1. https://railway.app → आपका project
2. Variables tab → Add Variable:
   - `DATA_GOV_API_KEY` = your_key
   - `TELEGRAM_BOT_TOKEN` = your_token
   - `PORT` = 8000

**आपका backend URL मिलेगा:**
`https://mandi-mitra-backend.up.railway.app`

---

## STEP 9 — Vercel पर Deploy (Frontend)

```bash
# Vercel CLI install करें
npm install -g vercel

# frontend/ folder में:
cd mandi-mitra/frontend
vercel --prod
```

**OR GitHub के through (recommended):**
1. GitHub पर new repo बनाएँ
2. Code push करें:
```bash
git init
git add .
git commit -m "मंडी मित्र v2"
git push origin main
```
3. https://vercel.com → "New Project" → GitHub repo select
4. Deploy!

**Frontend URL मिलेगी:** `https://mandi-mitra.vercel.app`

---

## STEP 10 — Frontend में Backend URL update करें

`frontend/index.html` में यह line update करें:
```javascript
const BACKEND = window.location.hostname === 'localhost'
  ? 'http://localhost:8000'
  : 'https://mandi-mitra-backend.up.railway.app';  // ← आपकी Railway URL
```

Vercel पर फिर deploy करें।

---

## STEP 11 — Telegram Mini App Connect करें

@BotFather को message करें:
```
/mybots
→ MandiMitraBot
→ Bot Settings
→ Menu Button
→ Configure Menu Button
→ URL: https://mandi-mitra.vercel.app
→ Text: मंडी भाव देखें 🌾
```

अब bot खोलें → नीचे "मंडी भाव देखें 🌾" button दिखेगा → click करने पर Mini App खुलेगा!

---

## API Endpoints — Quick Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/prices/?lat=&lng=&crops=wheat,chana` | GET | Main prices |
| `/prices/all-crops?lat=&lng=` | GET | All crops overview |
| `/prices/crop/{crop_key}?lat=&lng=` | GET | Single crop detail |
| `/mandis/nearby?lat=&lng=` | GET | Nearest mandis |
| `/mandis/all` | GET | All mandis list |
| `/users/` | POST | Save user profile |
| `/users/{id}` | GET | Get user profile |
| `/users/{id}/alerts` | PATCH | Update alerts |

---

## Common Errors & Solutions

| Error | Solution |
|-------|----------|
| `ModuleNotFoundError` | `pip install -r requirements.txt` dubara chalayein |
| `Connection refused` | Backend chal raha hai? `python main.py` chalayein |
| API returns empty | data.gov.in key check karein, mock data aayega anyway |
| CORS error | Backend mein CORS already allowed hai |
| GPS nahi mila | District manually chunein |

---

## Offline Mode

Backend nahi chale toh bhi app kaam karta hai!
Mock data automatically aayega — asli prices se thoda alag ho sakta hai.
Green dot = Live API, Yellow dot = Mock/Offline.

---

## Next Steps (Optional)

- [ ] APScheduler se roz 6 AM push notification
- [ ] Price history chart (7 din ka)
- [ ] Punjab/MP ke mandis add karein
- [ ] PWA banao (install on home screen)
