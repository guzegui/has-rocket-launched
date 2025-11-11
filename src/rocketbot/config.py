# settings.py
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    bot_token: str
    api_base: str
    default_video: str

def get_settings() -> Settings:
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    api_base = os.getenv("API_BASE", "https://framex.with-madrid.dev/api/").rstrip("/")
    default_video = os.getenv(
        "VIDEO_NAME", "Falcon Heavy Test Flight (Hosted Webcast)-wbSwFU6tY1c"
    )
    if not bot_token:
        raise SystemExit("Missing TELEGRAM_BOT_TOKEN")
    return Settings(
        bot_token=bot_token,
        api_base=api_base,
        default_video=default_video,
    )
