from dataclasses import dataclass
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_chat_model: str
    azure_speech_key: str
    azure_speech_region: str
    request_timeout: int = 60


def _secret(name: str, default: str = "") -> str:
    value = os.getenv(name, "")
    if value:
        return value
    try:
        return str(st.secrets.get(name, default))
    except Exception:
        return default


def get_settings() -> Settings:
    try:
        timeout = int(_secret("REQUEST_TIMEOUT", "60"))
    except (TypeError, ValueError) as exc:
        raise ValueError("REQUEST_TIMEOUT must be a positive integer.") from exc
    if timeout <= 0:
        raise ValueError("REQUEST_TIMEOUT must be a positive integer.")

    return Settings(
        groq_api_key=_secret("GROQ_API_KEY"),
        groq_chat_model=_secret("GROQ_CHAT_MODEL", "llama-3.3-70b-versatile"),
        azure_speech_key=_secret("AZURE_SPEECH_KEY"),
        azure_speech_region=_secret("AZURE_SPEECH_REGION"),
        request_timeout=timeout,
    )


LANGUAGES = {
    "English": {
        "label": "English (United States)",
        "translator_code": "en",
        "tts_provider": "groq",
        "tts_model": "canopylabs/orpheus-v1-english",
    },
    "Urdu": {
        "label": "Urdu (Pakistan)",
        "translator_code": "ur",
        "tts_provider": "azure",
        "tts_model": "",
    },
    "Arabic": {
        "label": "Arabic (Saudi Arabia)",
        "translator_code": "ar",
        "tts_provider": "groq",
        "tts_model": "canopylabs/orpheus-arabic-saudi",
    },
}

VOICES = {
    "English": {
        "Female": {"name": "Hannah", "voice_id": "hannah", "locale": "en-US"},
        "Male": {"name": "Troy", "voice_id": "troy", "locale": "en-US"},
    },
    "Urdu": {
        "Female": {"name": "Uzma", "voice_id": "ur-PK-UzmaNeural", "locale": "ur-PK"},
        "Male": {"name": "Asad", "voice_id": "ur-PK-AsadNeural", "locale": "ur-PK"},
    },
    "Arabic": {
        "Female": {"name": "Noura", "voice_id": "noura", "locale": "ar-SA"},
        "Male": {"name": "Fahad", "voice_id": "fahad", "locale": "ar-SA"},
    },
}
