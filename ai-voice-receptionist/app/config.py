from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    RETELL_API_KEY: str
    CALCOM_API_KEY: str
    CALCOM_EVENT_TYPE_ID: int
    BUSINESS_NAME: str = "My Business"
    BUSINESS_HOURS: str = "Monday-Friday 9AM-6PM"
    N8N_WEBHOOK_URL: str = ""
    class Config:
        env_file = ".env"

settings = Settings()
