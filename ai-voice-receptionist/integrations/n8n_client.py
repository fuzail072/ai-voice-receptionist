"""Posts call outcomes to n8n webhook for downstream automation."""
import httpx, logging
from typing import Dict
logger = logging.getLogger(__name__)

class N8NClient:
    def __init__(self, webhook_url: str):
        self.url = webhook_url

    async def post_call_outcome(self, data: Dict) -> None:
        if not self.url:
            logger.warning("N8N_WEBHOOK_URL not configured, skipping.")
            return
        try:
            async with httpx.AsyncClient(timeout=15) as c:
                r = await c.post(self.url, json=data)
                r.raise_for_status()
                logger.info(f"Call outcome posted to n8n: {data.get('call_id')}")
        except Exception as e:
            logger.error(f"Failed to post to n8n: {e}")
