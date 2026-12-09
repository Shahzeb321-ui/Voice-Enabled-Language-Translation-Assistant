import io
import streamlit as st
import requests
from gtts import gTTS
import speech_recognition as sr


st.set_page_config(page_title="AI Translation Assistant", page_icon="🌍", layout="centered")

LANGUAGES = [
    ("auto", "Auto Detect"),
    ("en", "English"),
    ("es", "Spanish"),
    ("fr", "French"),
    ("de", "German"),
    ("hi", "Hindi"),
    ("ar", "Arabic"),
    ("pt", "Portuguese"),
    ("zh", "Chinese"),
    ("ja", "Japanese"),
    ("ko", "Korean"),
    ("it", "Italian"),
    ("tr", "Turkish"),
    ("nl", "Dutch"),
]

st.title("Voice-Enabled Language Translation Assistant")
st.caption("Translate text through a Python web app using a public translation API.")

if "source_text" not in st.session_state:
    st.session_state.source_text = ""
if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""
if "status" not in st.session_state:
    st.session_state.status = "Enter text and press Translate."


def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    if not text.strip():
        raise ValueError("Please enter some text to translate.")

    params = {
        "client": "gtx",
        "sl": source_lang,
        "tl": target_lang,
        "dt": "t",
        "q": text,
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    response = requests.get(
        "https://translate.googleapis.com/translate_a/single",
        params=params,
        headers=headers,
        timeout=20,
    )
    response.raise_for_status()

    try:
        data = response.json()
    except ValueError as exc:
        raise ValueError("Translation service returned an invalid response.") from exc

    if not isinstance(data, list) or not data or not isinstance(data[0], list):
        raise ValueError("Translation service returned an unexpected response structure.")

    translated_parts = []
    for chunk in data[0]:
        if isinstance(chunk, list) and chunk:
            translated_parts.append(chunk[0])

    translated = "".join(translated_parts).strip()
    if not translated:
        raise ValueError("The translation service did not return a result.")
    return translated


def speak_text(text: str, lang_code: str) -> None:
    if not text.strip():
        st.warning("There is no translation to speak yet.")
        return

    try:
        audio_fp = io.BytesIO()
        gTTS(text=text, lang=lang_code, slow=False).write_to_fp(audio_fp)
        audio_fp.seek(0)
        st.audio(audio_fp.read(), format="audio/mp3")
    except Exception as exc:
        st.error(f"Text-to-speech failed: {exc}")


def listen_for_voice(lang_code: str) -> str:
    if sr is None:
        raise RuntimeError("Speech recognition is not installed in this environment.")

    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        st.info("Listening... speak now.")
        audio = recognizer.listen(source, timeout=8, phrase_time_limit=8)

    try:
        return recognizer.recognize_google(audio, language=lang_code)
    except Exception as exc:
        raise RuntimeError(f"Speech recognition failed: {exc}")


def transcribe_recorded_audio(audio_file, lang_code: str) -> str:
    if sr is None:
        raise RuntimeError("Speech recognition is not installed in this environment.")

    try:
        audio_bytes = io.BytesIO(audio_file.getvalue())
        with sr.AudioFile(audio_bytes) as source:
            recognizer = sr.Recognizer()
            audio = recognizer.record(source)
        return recognizer.recognize_google(audio, language=lang_code)
    except Exception as exc:
        raise RuntimeError(f"Speech recognition failed: {exc}")


with st.sidebar:
    st.header("Controls")
    st.write("Use the buttons below to translate, listen for speech, or speak the result.")
    st.markdown("- Translation uses LibreTranslate")
    st.markdown("- Speech input uses your local microphone when available")

col1, col2 = st.columns(2)
with col1:
    source_lang = st.selectbox("Translate from", options=[code for code, _ in LANGUAGES], format_func=lambda code: next(name for item_code, name in LANGUAGES if item_code == code))
with col2:
    target_lang = st.selectbox("Translate to", options=[code for code, _ in LANGUAGES if code != "auto"], format_func=lambda code: next(name for item_code, name in LANGUAGES if item_code == code))

if hasattr(st, "audio_input"):
    phone_audio = st.audio_input(
        "Record from phone microphone",
        help="Tap to record from this phone or tablet. Allow microphone access in your browser.",
    )
    if phone_audio is not None:
        try:
            recognition_lang = source_lang if source_lang != "auto" else "en"
            voice_text = transcribe_recorded_audio(phone_audio, recognition_lang)
            st.session_state.source_text = voice_text
            st.session_state.status = "Captured phone microphone input."
            st.success("Phone microphone recording captured.")
        except Exception as exc:
            st.session_state.status = str(exc)
            st.error(str(exc))
else:
    st.caption("Phone microphone recording requires Streamlit 1.42 or newer.")

source_text = st.text_area(
    "Source text",
    value=st.session_state.source_text,
    height=180,
    placeholder="Type text here or use voice input...",
    key="source_text_area",
)

button_col1, button_col2, button_col3 = st.columns(3)
with button_col1:
    if st.button("Translate"):
        try:
            translated = translate_text(source_text, source_lang, target_lang)
            st.session_state.source_text = source_text
            st.session_state.translated_text = translated
            st.session_state.status = "Translation complete."
            st.success("Translation complete.")
        except Exception as exc:
            st.session_state.translated_text = ""
            st.session_state.status = str(exc)
            st.error(str(exc))
with button_col2:
    if st.button("🎤 Listen"):
        try:
            voice_text = listen_for_voice(source_lang if source_lang != "auto" else "en")
            st.session_state.source_text = voice_text
            st.session_state.status = "Captured voice input."
            st.success("Captured voice input.")
        except Exception as exc:
            st.session_state.status = str(exc)
            st.error(str(exc))
with button_col3:
    if st.button("🔊 Speak translation"):
        speak_text(st.session_state.translated_text, target_lang)

st.subheader("Translation")
st.text_area(
    "Translated text",
    value=st.session_state.translated_text,
    height=180,
    disabled=True,
)
st.info(st.session_state.status)
