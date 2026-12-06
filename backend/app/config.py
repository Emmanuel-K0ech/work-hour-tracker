from dotenv import load_dotenv
from pathlib import Path
import os

ENV_PATH = Path(__file__).resolve().parent / ".env"

load_dotenv(dotenv_path=ENV_PATH)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
APP_ACCESS_KEY = os.getenv("APP_ACCESS_KEY")

if not APP_ACCESS_KEY:
    raise RuntimeError("APP_ACCESS_KEY is not configured")
