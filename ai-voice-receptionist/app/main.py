"""AI Voice Receptionist — FastAPI entrypoint"""
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.config import settings
from app.models import RetellCallEvent, AvailabilityRequest, BookingRequest
from app.cal_client import CalComClient
from app.retell_agent import build_system_prompt, TOOLS
from integrations.n8n_client import N8NClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Voice Receptionist", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

cal = CalComClient()
n8n = N8NClient(settings.N8N_WEBHOOK_URL)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "ai-voice-receptionist"}

@app.post("/webhook/retell/call")
async def retell_webhook(request: Request, bg: BackgroundTasks):
    """Receives all Retell call lifecycle events."""
    payload = await request.json()
    event = RetellCallEvent(**payload)
    logger.info(f"Retell event: {event.event} | call: {event.call_id}")
    if event.event == "call_ended" and event.transcript:
        bg.add_task(n8n.post_call_outcome, {
            "call_id": event.call_id,
            "transcript": event.transcript,
            "status": event.call_status,
            "analysis": event.call_analysis,
        })
    return {"status": "ok"}

@app.post("/tools/check-availability")
async def check_availability(req: AvailabilityRequest):
    """Retell LLM tool — returns available slots for a date."""
    slots = await cal.get_available_slots(req.date, req.timezone)
    if not slots:
        return {"available": False, "message": f"No available slots on {req.date}."}
    formatted = ", ".join([s["formatted"] for s in slots[:5]])
    return {"available": True, "slots": slots[:5], "message": f"Available times: {formatted}"}

@app.post("/tools/book-appointment")
async def book_appointment(req: BookingRequest):
    """Retell LLM tool — creates a Cal.com booking."""
    try:
        booking = await cal.book_slot(
            name=req.name, email=req.email, phone=req.phone or "",
            start_time=req.start_time, timezone=req.timezone, notes=req.notes or ""
        )
        return {
            "success": True,
            "booking_id": booking.get("uid"),
            "message": f"Appointment confirmed for {req.name} on {req.start_time}.",
        }
    except Exception as e:
        logger.error(f"Booking failed: {e}")
        return {"success": False, "message": "I was unable to complete the booking. Please try another time."}
