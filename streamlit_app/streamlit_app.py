import os
import io
from gtts import gTTS

import streamlit as st
from PIL import Image

from google import genai
from google.genai import types

import speech_recognition as sr
from st_audiorec import st_audiorec


# ---------------- CONFIG ----------------
GEMINI_MODEL = "gemini-2.0-flash"
API_KEY_ENV = "GEMINI_API_KEY"
# ----------------------------------------


@st.cache_resource
def get_gemini_client():
    """
    Initialize and cache the Gemini client.
    - Uses Streamlit secrets in hosted mode
    - Falls back to environment variable locally
    """
    api_key = None

    # 1) Try Streamlit secrets (for Streamlit Cloud)
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]

    # 2) Fallback to environment variable (for local dev)
    if not api_key:
        api_key = os.getenv(API_KEY_ENV)

    if not api_key:
        st.error(
            "Gemini API key not found. Set it in Streamlit secrets "
            "or as an environment variable GEMINI_API_KEY."
        )
        st.stop()

    return genai.Client(api_key=api_key)


def stt_from_audio_bytes(audio_bytes: bytes) -> str:
    """
    Run SpeechRecognition on raw audio bytes (WAV) and return text.
    Assumes st_audiorec returns WAV/PCM data.
    """
    recognizer = sr.Recognizer()

    # Wrap bytes in a file-like object for AudioFile
    audio_file = io.BytesIO(audio_bytes)

    with sr.AudioFile(audio_file) as source:
        audio = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        st.warning("Could not understand audio from microphone.")
        return ""
    except sr.RequestError as e:
        st.error(f"Speech recognition service error: {e}")
        return ""

def call_gemini(client, user_text: str, image_bytes: bytes | None = None) -> str:
    """
    Sends text (+ optional image) to Gemini and returns the reply text.
    Uses the new google-genai SDK style: text as str, image as PIL.Image.
    """
    # Build the text prompt
    prompt_text = (
        "You are a helpful assistant. The user said or typed:\n\n"
        f"\"{user_text}\"\n\n"
    )

    if image_bytes is not None:
        prompt_text += (
            "They also provided a camera image. Please:\n"
            "1. Answer the user's question.\n"
            "2. Describe any relevant visual details you can infer from the image "
            "(e.g., what the person is wearing, background, lighting, etc.).\n"
            "Respond in a concise paragraph.\n"
        )
    else:
        prompt_text += "Please respond concisely.\n"

    # Build the contents list: always include the text prompt
    contents = [prompt_text]

    # If we have an image, convert bytes -> PIL Image and append
    if image_bytes is not None:
        img = Image.open(io.BytesIO(image_bytes))
        contents.append(img)

    # Call Gemini
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
    )

    return response.text


def text_to_speech_bytes(text: str) -> bytes:
    """
    Convert text to speech using gTTS and return MP3 as raw bytes.
    """
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Empty text passed to TTS.")

    buf = io.BytesIO()
    tts = gTTS(text=cleaned, lang="en")
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf.getvalue()



def main():
    st.set_page_config(
        page_title="Gemini Mic + Camera Demo",
        page_icon="🎙️",
        layout="centered",
    )

    st.title("🎙️📷 Gemini Mic + Camera")
    st.write(
        "Speak into the microphone, capture an image from your camera, "
        "and send both to Gemini as a multimodal request."
    )

    client = get_gemini_client()

    st.subheader("1. Record from microphone")

    st.write("Click **Start** / **Stop** in the recorder below:")
    st.write("On first use, the browser will ask for mic permission. "
         "After allowing, click **Reset** and **Start** again to record.")


    audio_bytes = st_audiorec()  # custom Streamlit component

    recognized_text = ""

    if audio_bytes is not None:
        st.success("Audio recorded from mic.")
        # Optionally let the user listen back
        st.audio(audio_bytes, format="audio/wav")

        with st.spinner("Running speech-to-text..."):
            recognized_text = stt_from_audio_bytes(audio_bytes)

        if recognized_text:
            st.write("**Recognized from speech:**")
            st.info(recognized_text)

    st.subheader("2. Capture image from camera")
    camera_image = st.camera_input("Take a picture")

    image_bytes = None
    if camera_image is not None:
        image_bytes = camera_image.getvalue()
        st.image(camera_image, caption="Captured image")

    st.subheader("3. Edit or add text")

    # Allow the user to edit the recognized text or type new text
    default_text = recognized_text if recognized_text else ""
    user_text = st.text_area(
        "Your question / prompt",
        value=default_text,
        placeholder="You can type here or rely on the recognized speech above.",
    )


    if st.button("Ask Gemini"):
        if not user_text.strip():
            st.warning("Please provide some text (via mic or typing) before asking Gemini.")
            return

        with st.spinner("Calling Gemini..."):
            try:
                reply = call_gemini(client, user_text, image_bytes=image_bytes)
            except Exception as e:
                st.error(f"Error calling Gemini API: {e}")
                return

        st.subheader("💬 Gemini's reply")
        st.write(reply)

        # 🔊 Text-to-Speech playback
        with st.spinner("Generating speech..."):
            try:
                audio_bytes = text_to_speech_bytes(reply)
                st.audio(audio_bytes, format="audio/wav")
            except Exception as e:
                st.error(f"Error generating or playing audio: {e}")





if __name__ == "__main__":
    main()
