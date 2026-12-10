import requests

LANGUAGE_NAMES = {
    "en": "English",
    "ur": "Urdu as used in Pakistan",
    "ar": "Arabic",
}


def translate_text(text: str, target_language: str, settings) -> str:
    if target_language not in LANGUAGE_NAMES:
        raise ValueError("Unsupported output language.")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text to translate cannot be empty.")
    if not settings.groq_api_key:
        raise RuntimeError(
            "Missing GROQ_API_KEY. Add your Groq key to .env or Streamlit secrets."
        )

    target_name = LANGUAGE_NAMES[target_language]
    system_prompt = (
        "You are a professional translation engine. Translate the user's entire "
        "message into the requested language. Preserve meaning, tone, names, "
        "numbers, dates, punctuation, paragraph structure, and every detail. "
        "Do not summarize, explain, add notes, or omit anything. Return only "
        "the translation."
    )
    payload = {
        "model": settings.groq_chat_model,
        "temperature": 0.1,
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Translate this complete message into {target_name}.\n\n{text}",
            },
        ],
    }

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.groq_api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=settings.request_timeout,
    )
    if response.status_code >= 400:
        raise RuntimeError(
            f"Groq translation error ({response.status_code}): {response.text[:400]}"
        )

    try:
        translated = response.json()["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
        raise RuntimeError(
            "Groq returned an unexpected translation response."
        ) from exc
    if not translated:
        raise RuntimeError("Groq returned an empty translation.")
    return translated
