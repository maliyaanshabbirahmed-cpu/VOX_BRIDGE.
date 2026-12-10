import html

import requests

from core.audio_processor import combine_wav_files

GROQ_SPEECH_URL = "https://api.groq.com/openai/v1/audio/speech"


def _ssml(text: str, voice_id: str, locale: str, rate: str) -> str:
    safe_text = html.escape(text, quote=False)
    return (
        '<speak version="1.0" '
        'xmlns="http://www.w3.org/2001/10/synthesis" '
        f'xml:lang="{locale}"><voice name="{voice_id}">'
        f'<prosody rate="{rate}">{safe_text}</prosody></voice></speak>'
    )


def synthesize_speech(
    chunks, voice_id: str, locale: str, rate: str, settings, language: str
) -> bytes:
    if not chunks:
        raise ValueError("There is no translated text to speak.")

    if language in {"English", "Arabic"}:
        if not settings.groq_api_key:
            raise RuntimeError(
                "Missing GROQ_API_KEY. Add it to .env or Streamlit secrets."
            )

        model = (
            "canopylabs/orpheus-v1-english"
            if language == "English"
            else "canopylabs/orpheus-arabic-saudi"
        )
        speed = {"-15%": 0.85, "0%": 1.0, "+15%": 1.15}.get(rate, 1.0)
        audio_parts = []

        for index, chunk in enumerate(chunks, start=1):
            if len(chunk) > 200:
                raise ValueError(
                    "Groq Orpheus accepts a maximum of 200 characters per "
                    "speech request. Split the text into smaller segments."
                )
            response = requests.post(
                GROQ_SPEECH_URL,
                headers={
                    "Authorization": f"Bearer {settings.groq_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "input": chunk,
                    "voice": voice_id,
                    "response_format": "wav",
                    "speed": speed,
                },
                timeout=settings.request_timeout,
            )
            if response.status_code >= 400:
                raise RuntimeError(
                    f"Groq speech error on segment {index} "
                    f"({response.status_code}): {response.text[:400]}"
                )
            if not response.content.startswith(b"RIFF"):
                raise RuntimeError("Groq returned an invalid WAV audio response.")
            audio_parts.append(response.content)

        return combine_wav_files(audio_parts)

    if language == "Urdu":
        if not settings.azure_speech_key or not settings.azure_speech_region:
            raise RuntimeError(
                "Urdu speech requires AZURE_SPEECH_KEY and "
                "AZURE_SPEECH_REGION for an Azure Speech resource."
            )

        url = (
            f"https://{settings.azure_speech_region}."
            "tts.speech.microsoft.com/cognitiveservices/v1"
        )
        headers = {
            "Ocp-Apim-Subscription-Key": settings.azure_speech_key,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "riff-24khz-16bit-mono-pcm",
            "User-Agent": "VoxBridge-Streamlit",
        }
        audio_parts = []

        for index, chunk in enumerate(chunks, start=1):
            response = requests.post(
                url,
                headers=headers,
                data=_ssml(chunk, voice_id, locale, rate).encode("utf-8"),
                timeout=settings.request_timeout,
            )
            if response.status_code >= 400:
                raise RuntimeError(
                    f"Azure Urdu speech error on segment {index} "
                    f"({response.status_code}): {response.text[:300]}"
                )
            if not response.content.startswith(b"RIFF"):
                raise RuntimeError("Azure Speech returned an invalid WAV response.")
            audio_parts.append(response.content)

        return combine_wav_files(audio_parts)

    raise ValueError(f"Unsupported speech language: {language}")
