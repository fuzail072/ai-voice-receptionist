from pydantic import BaseModel
from typing import Optional, Dict, Any, List

class RetellCallEvent(BaseModel):
    event: str  # call_started, call_ended, call_analyzed
    call_id: str
    agent_id: Optional[str] = None
    call_status: Optional[str] = None
    transcript: Optional[str] = None
    call_analysis: Optional[Dict[str, Any]] = None

class AvailabilityRequest(BaseModel):
    date: str  # YYYY-MM-DD
    timezone: str = "America/New_York"

class BookingRequest(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    start_time: str  # ISO 8601
    timezone: str = "America/New_York"
    notes: Optional[str] = None

class SlotInfo(BaseModel):
    start: str
    end: str
    formatted: str
