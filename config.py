import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set in .env file")

MODEL_NAME: str = "gpt-4o-mini"
TEMPERATURE: float = 0.7


INTENTS = {
    "GREETING": "greeting",
    "INQUIRY": "inquiry",
    "HIGH_INTENT": "high_intent_lead"
}


REQUIRED_LEAD_FIELDS = ["name", "email", "platform"]


KNOWLEDGE_BASE_PATH: str = "knowledge_base.json"
