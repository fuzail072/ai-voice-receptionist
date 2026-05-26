"""Retell AI agent configuration and system prompt builder."""
from app.config import settings

def build_system_prompt() -> str:
    return f"""You are a professional AI receptionist for {settings.BUSINESS_NAME}.

Your job:
1. Greet the caller warmly and ask how you can help
2. For appointment requests: collect name, phone number, and preferred date/time
3. Use the check_availability tool to find open slots
4. Use the book_appointment tool to confirm the booking
5. Answer common questions about the business
6. If you cannot help, offer to have someone call them back

Business hours: {settings.BUSINESS_HOURS}

Tone: Warm, professional, concise. Keep responses under 2-3 sentences.
Always confirm the booking details before finalizing.
If no slots are available on the requested date, offer the next available day."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": "Check available appointment slots for a given date.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
                    "timezone": {"type": "string", "description": "Caller timezone, default America/New_York"},
                },
                "required": ["date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "book_appointment",
            "description": "Book an appointment for the caller.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                    "phone": {"type": "string"},
                    "start_time": {"type": "string", "description": "ISO 8601 datetime"},
                    "timezone": {"type": "string"},
                    "notes": {"type": "string"},
                },
                "required": ["name", "email", "start_time"],
            },
        },
    },
]
