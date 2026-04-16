# Godrej Capital Voice Agent — AI Analytics Platform

> Production-grade inbound voice agent dashboard powered by **ElevenLabs Conversational AI**, **React + Vite**, **FastAPI**, and **MongoDB Atlas**. Fully optimized for **Godrej Capital** loans and finance queries.

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 🏦 Branded Portal | Dedicated **Godrej Capital** dashboard with specialized theme |
| 🎙 Outbound Call Trigger | Dashboard button initiates ElevenLabs agent call via Twilio |
| 📝 Live Transcript | Post-call full transcript in chat-bubble view |
| 🔊 Audio Playback | Inline seek bar player with download |
| 📊 33 Data Points | All ElevenLabs conversation data grouped and displayed |
| 📈 Analytics | Success rate, outcome distribution, query categories, call volume |
| 🔐 JWT Auth | Secure login for the Godrej platform |
| 🪝 Webhook | Post-call ElevenLabs webhook → stores everything in MongoDB |
| ☁️ Render Deploy | Frontend (Static Site) + Backend (Web Service) |

---

## 🗂 Project Structure

```
talk2finance/
├── backend/               # Python FastAPI
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── auth/          # JWT login
│   │   ├── calls/         # Call records + initiate endpoint
│   │   ├── analytics/     # Stats & charts
│   │   ├── elevenlabs/    # API client + data parser
│   │   └── webhooks/      # Post-call webhook receiver
│   ├── tests/
│   ├── requirements.txt
│   ├── Procfile
│   └── render.yaml
│
└── frontend/              # React + Vite + Tailwind
    ├── src/
    │   ├── pages/         # Landing, Login, Dashboard, Calls, Analytics
    │   ├── components/    # Layout, Charts, CallDetail, AudioPlayer, Transcript
    │   ├── hooks/         # useCalls, useCallDetail, useStats
    │   ├── context/       # AuthContext (JWT + client_id)
    │   └── utils/         # Formatters, theming
    └── public/
        └── _redirects     # Render SPA routing
```

---

## 🚀 Quick Start

### Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
cp .env.example .env          # Fill in your keys
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Create Godrej admin user (run once)
curl -X POST http://localhost:8000/api/auth/seed-godrej-admin
```

### Frontend

```bash
cd frontend
cp .env.example .env          # VITE_API_BASE_URL=http://localhost:8000
npm install
npm run dev                   # http://localhost:5173
```

---

## 🔑 Environment Variables

### Backend `.env`

```env
APP_NAME=Talk2Finance
APP_ENV=production
SECRET_KEY=your-32-char-random-secret
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/
MONGODB_DB_NAME=talk2finance
ELEVENLABS_API_KEY=your-elevenlabs-api-key
ELEVENLABS_AGENT_ID_GODREJ=agent_3601kkvv2m23efqtmt6ptkty3bbq
ELEVENLABS_WEBHOOK_SECRET=your-webhook-secret
TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
TWILIO_PHONE_NUMBER=your-twilio-phone-number
CLIENT_ID=godrej
```

### Frontend `.env`

```env
VITE_API_BASE_URL=https://talk2finance-backend.onrender.com
VITE_CLIENT_ID=godrej
```

---

## 🌐 Deploy to Render

### Backend — Web Service
- **Root**: `backend`
- **Build**: `pip install -r requirements.txt`
- **Start**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Set all env vars in Render dashboard

### Frontend — Static Site
- **Root**: `frontend`
- **Build**: `npm install && npm run build`
- **Publish**: `dist`
- **Env**: `VITE_API_BASE_URL=https://talk2finance-backend.onrender.com`

---

## 🪝 ElevenLabs Webhook Setup

In ElevenLabs → Agent → Advanced tab → Post-call webhook:

```
URL:    https://talk2finance-backend.onrender.com/api/webhooks/elevenlabs
Events: ✅ Transcript  ✅ Audio  ✅ Data Collection
Secret: (match ELEVENLABS_WEBHOOK_SECRET)
```

---

## 🔐 Default Credentials

| Platform       | Email                   | Password           |
|----------------|-------------------------|--------------------|
| Godrej Capital | admin@godrejcapital.in  | GodrejAdmin@1234   |

> **Change default passwords immediately after first deploy!**

---

## API Reference

```
POST /api/auth/login                 → { access_token, client_id, name }
POST /api/auth/seed-godrej-admin     → Create Godrej admin

POST /api/calls/initiate             → Trigger outbound call
GET  /api/calls                      → Paginated call list
GET  /api/calls/:id                  → Full call detail

GET  /api/analytics/summary          → Dashboard KPIs
GET  /api/analytics/volume?days=30   → Call volume chart
GET  /api/analytics/outcomes         → Outcome pie
GET  /api/analytics/satisfaction     → Satisfaction bar
GET  /api/analytics/query-categories → Query topics

POST /api/webhooks/elevenlabs        → ElevenLabs post-call webhook
GET  /health                         → Health check
```

---

## 📞 Agent Config

- **Agent ID**: `agent_3601kkvv2m23efqtmt6ptkty3bbq`
- **Twilio Number**: set via `TWILIO_PHONE_NUMBER` env var
- **Twilio SID**: set via `TWILIO_ACCOUNT_SID` env var
