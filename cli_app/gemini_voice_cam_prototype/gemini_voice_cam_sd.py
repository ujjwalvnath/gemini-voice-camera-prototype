import os
import cv2
import time
import pyttsx3
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr

from google import genai
from google.genai import types


# ------------- CONFIG -------------
GEMINI_MODEL = "gemini-2.0-flash"   # or "gemini-2.5-flash" if available to you
API_KEY_ENV = "GEMINI_API_KEY"
RECORD_SECONDS = 6                  # how long to record from mic
SAMPLE_RATE = 16000                 # good for STT
TMP_AUDIO_PATH = "user_input.wav"
# ----------------------------------


def init_gemini_client():
    api_key = os.getenv(API_KEY_ENV)
    if not api_key:
        raise RuntimeError(
            f"{API_KEY_ENV} not set. Please export your Gemini API key as an env variable."
        )
    client = genai.Client(api_key=api_key)
    return client


def record_audio_with_sounddevice(duration=RECORD_SECONDS,
                                  samplerate=SAMPLE_RATE,
                                  filename=TMP_AUDIO_PATH):
    """
    Records from the default microphone using sounddevice and saves to WAV.
    No PyAudio required.
    """
    print(f"🎤 Recording for {duration} seconds... Speak now.")
    recording = sd.rec(
        int(duration * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype="float32",
    )
    sd.wait()  # block until recording is done
    print("⏹️  Recording finished, saving to file...")

    # Save as WAV using soundfile
    sf.write(filename, recording, samplerate)
    print(f"✅ Audio saved to {filename}")
    return filename


def speech_to_text_from_file(wav_path):
    """
    Uses SpeechRecognition to convert a WAV file to text.
    """
    recognizer = sr.Recognizer()
    with sr.AudioFile(wav_path) as source:
        audio = recognizer.record(source)

    print("🧠 Running speech recognition...")
    try:
        text = recognizer.recognize_google(audio)
        print(f"📝 Recognized text: {text}")
        return text
    except sr.UnknownValueError:
        print("❌ Could not understand audio.")
        return ""
    except sr.RequestError as e:
        print(f"❌ Speech recognition service error: {e}")
        return ""

'''
def capture_single_frame(camera_index=0):
    """
    Captures a single frame from the webcam and returns it as a numpy array (BGR).
    """
    print("📷 Opening camera...")
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        raise RuntimeError("Could not open webcam. Check camera index / permissions.")

    ret, frame = cap.read()
    cap.release()

    if not ret or frame is None:
        raise RuntimeError("Failed to capture image from webcam.")

    print("📷 Captured one frame from camera.")
    # Show the image in a smaller popup size
    #cv2.namedWindow("Captured Image", cv2.WINDOW_NORMAL)
    #cv2.resizeWindow("Captured Image", 640, 480)
    #cv2.imshow("Captured Image", frame)
    
    preview = cv2.resize(frame, (640, 480))
    cv2.imshow("Captured Image", preview)
    #cv2.waitKey(0)        # Wait until a key is pressed
    #cv2.destroyAllWindows()

    return frame
'''


def capture_single_frame(camera_index=0, warmup_frames=20):
    """
    Captures a single frame from the webcam and returns it as a numpy array (BGR).

    - Uses AVFoundation backend on macOS
    - Discards a few initial frames to let the camera auto-adjust
    - Falls back to another camera index if needed
    """
    print("📷 Opening camera...")

    # Try with AVFoundation backend (better on macOS)
    cap = cv2.VideoCapture(camera_index, cv2.CAP_AVFOUNDATION)

    if not cap.isOpened():
        print(f"⚠️ Could not open camera index {camera_index} with AVFOUNDATION. Trying default backend...")
        cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        # Fallback: try another index (e.g., external webcam)
        print(f"⚠️ Camera index {camera_index} failed. Trying index 1...")
        cap = cv2.VideoCapture(1, cv2.CAP_AVFOUNDATION)
        if not cap.isOpened():
            cap = cv2.VideoCapture(1)

    if not cap.isOpened():
        raise RuntimeError("❌ Could not open any webcam. Check camera index / permissions.")

    # Warm-up: grab and throw away a few frames
    print(f"🎞️ Warming up camera with {warmup_frames} frames...")
    for _ in range(warmup_frames):
        ret, _ = cap.read()
        if not ret:
            time.sleep(0.05)

    # Now capture the actual frame
    ret, frame = cap.read()
    cap.release()

    if not ret or frame is None:
        raise RuntimeError("❌ Failed to capture image from webcam (got empty/black frame).")

    print("📷 Captured one frame from camera.")
    preview = cv2.resize(frame, (640, 480))
    cv2.imshow("Captured Image", preview)
    return frame


def ask_gemini_with_text_and_image(client, user_text, frame_bgr):
    """
    Sends both speech text and captured image to Gemini and returns the response text.
    """
    # Convert OpenCV BGR frame to JPEG bytes
    success, buffer = cv2.imencode(".jpg", frame_bgr)
    if not success:
        raise RuntimeError("Failed to encode frame as JPEG.")
    image_bytes = buffer.tobytes()

    image_part = types.Part.from_bytes(
        data=image_bytes,
        mime_type="image/jpeg",
    )

    prompt_text = (
        "You are a helpful assistant. The user spoke the following text (from speech recognition):\n\n"
        f"\"{user_text}\"\n\n"
        "Please:\n"
        "1. Understand and answer the user's spoken question.\n"
        "2. Also describe anything relevant you can infer from the attached camera image "
        "(for example what the person is wearing, background, lighting, etc.).\n"
        "Respond in a single short paragraph."
    )

    print("🤖 Sending request to Gemini...")

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[
            types.Part.from_text(text=prompt_text),
            image_part,
        ],
    )

    reply_text = response.text
    print("🤖 Gemini reply:", reply_text)
    return reply_text


def speak_text(reply_text):
    """
    Uses pyttsx3 to speak the reply out loud.
    On macOS this uses the system TTS voices.
    """
    print("🔊 Speaking reply...")
    engine = pyttsx3.init()
    engine.say(reply_text)
    engine.runAndWait()


def main():
    print("=== Gemini Voice + Camera Prototype ===")

    # 0. Init Gemini client
    client = init_gemini_client()

    # 1. Record audio with sounddevice and save to WAV
    wav_path = record_audio_with_sounddevice()

    # 2. Speech-to-Text from WAV
    user_text = speech_to_text_from_file(wav_path)
    if not user_text:
        print("No text recognized from speech. Exiting.")
        return

    # 3. Capture a single image frame from camera
    frame = capture_single_frame()

    # 4. Send text + image to Gemini
    reply_text = ask_gemini_with_text_and_image(client, user_text, frame)

    # 5. Convert reply to speech and play
    speak_text(reply_text)

    print("✅ Done. Exiting.")


if __name__ == "__main__":
    main()
