# Voice-Enabled-Language-Translation-Assistant
Overview
A Streamlit-based web application that lets users translate text between 13+ languages, with support for both voice input and audio playback of translations. It combines text translation, speech-to-text, and text-to-speech into a single, simple interface.
# Key Features

Text Translation — Translates text between languages (English, Spanish, French, German, Hindi, Arabic, Portuguese, Chinese, Japanese, Korean, Italian, Turkish, Dutch) using Google's translation endpoint, with auto-detect support for the source language.
Voice Input (🎤 Listen) — Captures speech from the user's microphone and converts it to text using Google's speech recognition, which then populates the source text box.
Text-to-Speech (🔊 Speak translation) — Converts the translated text into spoken audio (via gTTS) that plays back directly in the browser.
Simple, Clean UI — Two dropdowns for source/target language, a text input area, three action buttons, and a read-only output area showing the translation, with status messages guiding the user at each step.

# Tech Stack

streamlit — web app framework/UI
requests — calls the translation API
gTTS (Google Text-to-Speech) — generates spoken audio from translated text
SpeechRecognition — captures and transcribes microphone input

# Typical Use Case
Someone types or speaks a phrase in one language, selects a target language, hits Translate, and gets back the translated text — which they can also have read aloud.
