"""Cal.com API v2 Client"""
import httpx, logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from app.config import settings

logger = logging.getLogger(__name__)
BASE = "https://api.cal.com/v1"

class CalComClient:
    def __init__(self):
        self.params = {"apiKey": settings.CALCOM_API_KEY}
        self.event_type_id = settings.CALCOM_EVENT_TYPE_ID

    async def get_available_slots(self, date: str, timezone: str = "UTC") -> List[Dict]:
        """Get available time slots for a given date."""
        start = f"{date}T00:00:00Z"
        end_dt = datetime.strptime(date, "%Y-%m-%d") + timedelta(days=1)
        end = end_dt.strftime("%Y-%m-%dT00:00:00Z")
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.get(f"{BASE}/slots", params={
                **self.params,
                "eventTypeId": self.event_type_id,
                "startTime": start,
                "endTime": end,
                "timeZone": timezone,
            })
            r.raise_for_status()
            data = r.json()
        slots = data.get("slots", {}).get(date, [])
        return [{"time": s["time"], "formatted": self._format_time(s["time"], timezone)} for s in slots]

    async def book_slot(self, name: str, email: str, start_time: str, timezone: str, phone: str = "", notes: str = "") -> Dict:
        """Create a booking on Cal.com."""
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(f"{BASE}/bookings", params=self.params, json={
                "eventTypeId": self.event_type_id,
                "start": start_time,
                "timeZone": timezone,
                "responses": {"name": name, "email": email, "phone": phone, "notes": notes},
                "metadata": {},
                "language": "en",
            })
            r.raise_for_status()
            return r.json()

    def _format_time(self, iso_time: str, timezone: str) -> str:
        try:
            dt = datetime.fromisoformat(iso_time.replace("Z", "+00:00"))
            return dt.strftime("%I:%M %p")
        except Exception:
            return iso_time
