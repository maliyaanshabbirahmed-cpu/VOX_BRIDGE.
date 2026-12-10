import streamlit as st

from config.settings import get_settings, LANGUAGES, VOICES
from core.text_processor import validate_english_text, split_text
from core.translator import translate_text
from core.speech_engine import synthesize_speech
from core.audio_processor import wav_to_mp3
from components.ui import load_css, render_header

st.set_page_config(
    page_title="VoxBridge | AI Voice Messenger",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_css()
settings = get_settings()
render_header()

with st.sidebar:
    st.markdown("### VOXBRIDGE")
    st.caption("Accessible communication studio")
    st.markdown("---")
    target_label = st.selectbox("Output language", list(LANGUAGES.keys()), index=1)
    language = LANGUAGES[target_label]
    voice_gender = st.radio("Voice", ["Female", "Male"], horizontal=True)
    voice = VOICES[target_label][voice_gender]
    speed_label = st.select_slider(
        "Speaking speed", options=["Slow", "Normal", "Fast"], value="Normal"
    )
    speed = {"Slow": "-15%", "Normal": "0%", "Fast": "+15%"}[speed_label]
    st.markdown("---")
    st.markdown("**Selected voice**")
    st.write(f"{voice['name']} · {voice_gender}")
    st.caption(f"Locale: {voice['locale']}")
    st.markdown("---")
    st.caption(
        "Your text is processed only when you press Generate. Configure your "
        "Groq key in `.env` or Streamlit secrets. Urdu audio additionally "
        "requires Azure Speech."
    )

left, right = st.columns([1.08, 0.92], gap="large")
with left:
    st.markdown('<div class="section-kicker">MESSAGE COMPOSER</div>', unsafe_allow_html=True)
    st.markdown("## Write your message")
    st.markdown(
        '<p class="muted">Enter your message in English. VoxBridge translates '
        "it and creates a spoken voice note.</p>",
        unsafe_allow_html=True,
    )
    message = st.text_area(
        "Message in English",
        height=260,
        max_chars=20000,
        placeholder="Type the message you want someone to hear…",
        label_visibility="collapsed",
    )
    count = len(message.strip())
    st.markdown(
        f'<div class="counter">{count:,} / 20,000 characters</div>',
        unsafe_allow_html=True,
    )
    generate = st.button(
        "Translate & generate voice note",
        type="primary",
        use_container_width=True,
        disabled=not bool(message.strip()),
    )
    st.caption(
        "Please review the translated text before sharing. Machine translation "
        "can make mistakes, especially with names, idioms and ambiguous wording."
    )

with right:
    st.markdown('<div class="section-kicker">OUTPUT PREVIEW</div>', unsafe_allow_html=True)
    st.markdown("## Your voice note")
    st.markdown('<div class="preview-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="language-pill">{language["label"]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="voice-name">{voice["name"]}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="muted">{voice_gender} voice · {speed_label.lower()} pace</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="wave">▂ ▅ ▃ ▇ ▄ ▆ ▂ ▅ ▇ ▃ ▆ ▄ ▂ ▇ ▅ ▃ ▆ ▂ ▄ ▇ ▃ ▅ ▂ ▆</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="muted">Your audio preview will appear here after generation.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

if generate:
    ok, error = validate_english_text(message)
    if not ok:
        st.error(error)
        st.stop()
    if not settings.groq_api_key:
        st.error(
            "API configuration is incomplete. Add GROQ_API_KEY to your .env "
            "file or Streamlit secrets."
        )
        st.info("See SETUP.md for step-by-step setup instructions.")
        st.stop()
    if target_label == "Urdu" and (
        not settings.azure_speech_key or not settings.azure_speech_region
    ):
        st.error(
            "Urdu audio requires an Azure Speech key and region. Groq still "
            "handles Urdu translation."
        )
        st.info(
            "Add AZURE_SPEECH_KEY and AZURE_SPEECH_REGION to enable Urdu voice notes."
        )
        st.stop()

    try:
        with st.status("Preparing your voice note…", expanded=True) as status:
            st.write("1/3 · Translating your message")
            translated = translate_text(
                message.strip(), language["translator_code"], settings
            )
            if not translated.strip():
                raise RuntimeError("The translation service returned an empty result.")

            st.write("2/3 · Preparing natural speech")
            # Orpheus accepts at most 200 characters per request. Keep a margin.
            speech_limit = 180 if target_label in {"English", "Arabic"} else 4500
            chunks = split_text(translated, max_chars=speech_limit)
            audio = synthesize_speech(
                chunks, voice["voice_id"], voice["locale"], speed, settings, target_label
            )

            st.write("3/3 · Finalizing audio")
            status.update(
                label="Voice note generated", state="complete", expanded=False
            )

        st.session_state["last_result"] = {
            "source": message.strip(),
            "translated": translated,
            "audio": audio,
            "language": language["label"],
            "voice": voice["name"],
            "gender": voice_gender,
        }
    except Exception as exc:
        st.error(f"Generation failed: {exc}")
        st.caption(
            "Check your Groq key, any required Azure Speech region, network "
            "connection and service quota. No audio was saved."
        )

result = st.session_state.get("last_result")
if result:
    st.markdown("---")
    st.markdown("## Generated message")
    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown("**Original English**")
        st.text_area(
            "Original message",
            result["source"],
            height=160,
            disabled=True,
            label_visibility="collapsed",
            key="original_result",
        )
    with col_b:
        st.markdown(f'**Translation · {result["language"]}**')
        st.text_area(
            "Translated message",
            result["translated"],
            height=160,
            disabled=True,
            label_visibility="collapsed",
            key="translated_result",
        )

    st.markdown("### Listen to your voice note")
    st.audio(result["audio"], format="audio/wav")
    col_wav, col_mp3 = st.columns(2)
    with col_wav:
        st.download_button(
            "Download WAV voice note",
            data=result["audio"],
            file_name="voxbridge_voice_note.wav",
            mime="audio/wav",
            use_container_width=True,
        )
    with col_mp3:
        try:
            mp3_data = wav_to_mp3(result["audio"])
            st.download_button(
                "Download MP3 voice note",
                data=mp3_data,
                file_name="voxbridge_voice_note.mp3",
                mime="audio/mpeg",
                use_container_width=True,
            )
        except RuntimeError:
            st.button(
                "MP3 unavailable — install FFmpeg",
                disabled=True,
                use_container_width=True,
            )
    st.caption(
        f'Voice: {result["voice"]} ({result["gender"]}) · '
        f'Language: {result["language"]}'
    )
