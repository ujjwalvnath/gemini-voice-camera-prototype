# Gemini Voice + Camera Prototype

This project implements a simple proof-of-concept interface to the **Google Gemini API**, allowing a user to:

1. 🎤 **Speak** into the microphone  
2. 🧠 Convert speech → text (STT)  
3. 📷 **Capture a webcam image**  
4. 🤖 Send both the text + image to **Gemini (gemini-2.0-flash)**  
5. 🗣️ Hear Gemini’s reply spoken aloud  

This is a lightweight, local prototype intended for learning and testing multimodal AI interactions.

---

## 🚀 Features

- **Voice recording** via `sounddevice`
- **Speech-to-Text** using `SpeechRecognition` + Google Web Speech API
- **Webcam capture** using OpenCV with:
  - warm-up frames to avoid black images
  - automatic preview window (resized)
- **Multimodal Gemini request** (text + image)
- **TTS reply** spoken via `pyttsx3`
- Clean terminal logging of:
  - Recognized speech text
  - Captured image preview
  - Gemini’s generated response

---

## 📦 Requirements

- macOS or Linux  
- Python **3.9+**  
- Working **microphone** and **camera**  
- A **Gemini API Key** (get one at https://aistudio.google.com)

---

## 📁 Project Structure

```
project-folder/
│
├── gemini_voice_camera.py       # main script
├── requirements.txt
├── README.md
├── .gitignore
└── venv/                        # virtual environment (not committed)
```

---

## 🔧 Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/ujjwalvnath/gemini-voice-camera-prototype.git
cd gemini-voice-camera-prototype
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate           # macOS / Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your Gemini API Key

```bash
export GEMINI_API_KEY="YOUR_API_KEY"
```

Get your key here → https://aistudio.google.com → **API Keys**

---

## ▶️ Running the Prototype

```bash
python gemini_voice_camera.py
```

Flow:

1. Records **6 seconds** of audio  
2. Performs speech-to-text  
3. Captures a webcam frame  
4. Shows a preview window  
5. Sends inputs to Gemini  
6. Speaks Gemini’s response aloud  

---

## 🛠️ Troubleshooting

### Camera shows black frame
- Ensure camera permissions  
- Warm-up frames included  
- Try switching camera index (0 → 1)

### 429 Errors (RESOURCE_EXHAUSTED)
- Free quota exceeded  
- Enable billing on Google Cloud  
- Use `gemini-2.0-flash`

### Mic / camera not detected
Check:
**System Settings → Privacy & Security → Microphone / Camera**

---

## 🛡️ Security

```
venv/
.env
__pycache__/
*.pyc
.DS_Store
```

---

## 📜 License

MIT or your preferred license.
