# VoxBridge deployment and setup

## Streamlit Community Cloud

1. Revoke any key previously shared in chat or elsewhere, then create a replacement Groq API key.
2. Push the project to GitHub. Do not upload `.env` or `.streamlit/secrets.toml`.
3. Create a Streamlit Community Cloud app using this repository and `app.py` as the main file.
4. In **App → Settings → Secrets**, paste this TOML and replace the placeholder:

```toml
GROQ_API_KEY = "your_new_groq_api_key"
GROQ_CHAT_MODEL = "llama-3.3-70b-versatile"
AZURE_SPEECH_KEY = ""
AZURE_SPEECH_REGION = ""
REQUEST_TIMEOUT = "60"
```

5. Save, deploy, and test the app. Urdu audio requires valid Azure Speech credentials and region; Groq alone supports translation but not the configured Urdu speech provider.

## Local Windows setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
streamlit run app.py
```

Set `GROQ_API_KEY` in `.env`. Keep `.env` private; it is excluded by `.gitignore`.

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Notes

- Groq Orpheus requests are limited to 200 input characters; the app splits English and Arabic speech text into smaller segments.
- Urdu translation uses Groq; Urdu speech uses Azure Speech.
- MP3 export requires FFmpeg. WAV download does not.
- Review translations before sharing.
