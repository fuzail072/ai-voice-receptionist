# 📞 AI Voice Receptionist

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python"/>
  <img src="https://img.shields.io/badge/Retell%20AI-Voice-purple?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Cal.com-Booking-black?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/n8n-Orchestration-orange?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/status-production-brightgreen?style=for-the-badge"/>
</p>

> **A fully automated AI voice receptionist that answers inbound calls, holds natural conversations, checks real-time calendar availability, and books appointments — without a human ever touching it. Built with Retell AI, Cal.com, and n8n.**

Deployed for a service business client receiving 50+ inbound calls per week. Handles appointment bookings, FAQs, and lead capture 24/7.

---

## What It Does

1. Inbound call arrives → Retell AI answers with a natural AI voice
2. AI agent asks caller name, reason for call, preferred time
3. System checks Cal.com for real-time slot availability
4. If available → books appointment, sends SMS/email confirmation
5. If unavailable → offers next 3 available slots
6. All call data (transcript, booking, outcome) logged via n8n

---

## Architecture

```
Inbound Call
     |
     v
[Retell AI]              Natural voice conversation
     | LLM tool calls
     v
[FastAPI Webhook Server]
     |
     +---> /check-availability  --> [Cal.com API]
     |                               returns free slots
     +---> /book-appointment    --> [Cal.com API]
     |                               creates booking
     +---> /call-ended          --> [n8n Webhook]
                                     logs transcript + outcome
                                     sends confirmation SMS/email
```

---

## Project Structure

```
ai-voice-receptionist/
├── app/
│   ├── main.py              # FastAPI — Retell webhook + tool endpoints
│   ├── config.py            # Environment settings
│   ├── models.py            # Retell payload schemas
│   ├── retell_agent.py      # Agent config + LLM prompt builder
│   └── cal_client.py        # Cal.com API v2 wrapper
├── integrations/
│   └── n8n_client.py        # Posts call outcomes to n8n webhook
├── n8n/
│   └── voice_receptionist_workflow.json   # Importable n8n workflow
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## Setup

```bash
git clone https://github.com/fuzailraza/ai-voice-receptionist.git
cd ai-voice-receptionist
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Retell AI Configuration

1. Create an agent in [Retell AI dashboard](https://retellai.com)
2. Set Webhook URL: `https://your-domain.com/webhook/retell/call`
3. Add LLM tools:
   - `check_availability` → `POST https://your-domain.com/tools/check-availability`
   - `book_appointment` → `POST https://your-domain.com/tools/book-appointment`

### Cal.com Configuration

1. Get API key from Cal.com Settings → Developer → API Keys
2. Find your Event Type ID from the Cal.com dashboard URL

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/webhook/retell/call` | Retell call lifecycle events |
| `POST` | `/tools/check-availability` | Retell LLM tool — check open slots |
| `POST` | `/tools/book-appointment` | Retell LLM tool — create booking |
| `GET`  | `/health` | Health check |

---

## Agent Prompt

The AI receptionist is configured with a system prompt that covers:
- Business name, hours, services offered
- How to handle common FAQs
- Booking flow (collect name, phone, reason, preferred time)
- Tone: warm, professional, concise

See `app/retell_agent.py` for the full configurable prompt template.

---

## n8n Workflow

Import `n8n/voice_receptionist_workflow.json` into your n8n instance.

The workflow:
1. Receives call outcome webhook
2. Routes on outcome: `booked` / `no_answer` / `callback_requested`
3. Sends confirmation email via Gmail node
4. Logs to Google Sheets CRM row

---

## Environment Variables

```env
RETELL_API_KEY=key_...
CALCOM_API_KEY=cal_...
CALCOM_EVENT_TYPE_ID=12345
BUSINESS_NAME=Acme Services
BUSINESS_HOURS=Monday-Friday 9AM-6PM EST
N8N_WEBHOOK_URL=https://your-n8n.com/webhook/voice-receptionist
```

---

*Built by Fuzail Raza — AI Automation Engineer*
