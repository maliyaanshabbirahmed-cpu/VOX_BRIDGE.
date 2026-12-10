# VoxBridge — AI Voice Messenger

VoxBridge converts an English-written message into a translated spoken voice note.

## Features

- English source-message validation
- Translation into English, Urdu (Pakistan), and Arabic
- Groq Orpheus speech for English and Saudi Arabic
- Optional Azure Speech voices for Urdu audio
- Translation preview and WAV download
- Optional MP3 export when FFmpeg is installed
- Long-message segmentation and WAV merging
- Streamlit interface

## Provider requirements

- **Groq API key:** required for translation and English/Arabic speech.
- **Azure Speech key and region:** optional; required only for Urdu audio.
- **FFmpeg:** optional; required only for MP3 export. WAV output does not require it.

## Deploy to Streamlit Community Cloud

1. Revoke any API key that has been pasted into a chat, email, public issue, or repository. Create a fresh Groq key.
2. Upload this project to a GitHub repository. Keep `.env`, `.streamlit/secrets.toml`, and all real credentials out of GitHub; `.gitignore` excludes them.
3. In Streamlit Community Cloud, create a new app and select the repository, branch, and `app.py` as the main file.
4. Open the app's **Settings → Secrets** and add the following TOML, replacing the placeholder with your newly generated Groq key:

```toml
GROQ_API_KEY = "your_new_groq_api_key"
GROQ_CHAT_MODEL = "llama-3.3-70b-versatile"
AZURE_SPEECH_KEY = ""
AZURE_SPEECH_REGION = ""
REQUEST_TIMEOUT = "60"
```

5. Save the secrets and deploy/reboot the app. Test translation and English/Arabic audio. Urdu audio will remain unavailable until you add valid Azure Speech credentials and region.

A copy of the secrets template is provided at `.streamlit/secrets.toml.example`. Do not rename it to a real secrets file and commit it with credentials.

## Run locally (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
streamlit run app.py
```

Put your own Groq key in `.env` as `GROQ_API_KEY=...`. Never commit or share `.env`.

## Run tests

From the project root:

```powershell
python -m unittest discover -s tests -v
```

## Privacy and accuracy

Messages are sent to Groq for translation and speech generation, and to Azure Speech for Urdu audio. The app does not intentionally save messages to a database; the latest result is held in Streamlit session state while the session is active. Review translations before sharing, especially names, dates, numbers, and idioms. Do not submit sensitive information unless you are comfortable with the providers' data-handling terms.
