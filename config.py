# config.py
import os
from dotenv import load_dotenv

# Load .env once at startup
load_dotenv()


class Settings:
    def __init__(self):
        self.DATABASE_URL = os.getenv("DATABASE_URL")
        self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
        self.GENAI_MODEL_NAME = os.getenv("GENAI_MODEL_NAME", "gemini-2.0-flash")

        if not self.DATABASE_URL:
            raise RuntimeError("DATABASE_URL is not set")
        if not self.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set")


settings = Settings()

# Optional debug
if __name__ == "__main__":
    from urllib.parse import urlparse

    parsed = urlparse(settings.DATABASE_URL)
    print("DEBUG: RAW DATABASE_URL =", settings.DATABASE_URL)
    print("DEBUG: DB HOST =", parsed.hostname)
    print("DEBUG: DB PORT =", parsed.port)