# 🎬 AI Smart Video Player

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![React Native](https://img.shields.io/badge/React%20Native-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![OpenAI Whisper](https://img.shields.io/badge/Whisper-412991?style=for-the-badge&logo=openai&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)

> A mobile video player powered by AI — featuring offline speech-to-text transcription, automatic translation, AI dubbing, and video upscaling. No cloud APIs required.

---

## 📌 Table of Contents

- [Project Overview](#-project-overview)
- [Features](#-features)
- [Architecture](#️-architecture)
- [Tech Stack](#️-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [How It Works](#-how-it-works)
- [Known Limitations](#-known-limitations)
- [Author](#-author)

---

## 📋 Project Overview

The **AI Smart Video Player** is a full-stack mobile application that brings AI-powered capabilities to local video playback. It combines a **React Native mobile frontend** with a **Python Flask backend** to process videos with on-device intelligence — no internet connection or paid API needed.

The core idea: play any local video and let AI automatically transcribe, translate, and dub it — all offline.

---

## ✨ Features

| Feature | Description | Technology |
|---------|-------------|------------|
| 📽️ Video Playback | Play local videos on Android | react-native-video |
| 🔍 AI Upscaling | Resolution enhancement via Lanczos interpolation | OpenCV |
| 🎙️ Speech-to-Text | High-accuracy offline transcription | OpenAI Whisper |
| 🌐 Translation | Offline multilingual translation | Argos Translate |
| 🔊 AI Dubbing | Automated voice generation over translated text | gTTS |
| 🎚️ Audio Mixing | Original audio preserved at reduced volume under dubbed speech | MoviePy |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│             Mobile App (React Native)        │
│                                             │
│  ┌─────────────┐      ┌──────────────────┐  │
│  │ Video Player │      │  File Picker     │  │
│  │ (RN-Video)  │      │  (Doc Picker)    │  │
│  └──────┬──────┘      └────────┬─────────┘  │
│         │                      │             │
└─────────┼──────────────────────┼─────────────┘
          │   HTTP (Flask API)   │
          ▼                      ▼
┌─────────────────────────────────────────────┐
│              Backend (Flask / Python)        │
│                                             │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐ │
│  │ Whisper  │  │  Argos   │  │  OpenCV   │ │
│  │ (STT)    │→ │ Translate│→ │ Upscaling │ │
│  └──────────┘  └──────────┘  └───────────┘ │
│                      │                      │
│               ┌──────┴──────┐               │
│               │ gTTS + MoviePy              │
│               │ (Dub + Mix)  │               │
│               └─────────────┘               │
└─────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

**Frontend (Mobile App)**

| Technology | Purpose |
|-----------|---------|
| React Native | Cross-platform mobile framework |
| react-native-video | Video playback component |
| react-native-document-picker | Local file selection |

**Backend (AI Server)**

| Technology | Purpose |
|-----------|---------|
| Flask | Lightweight Python web server |
| OpenAI Whisper | Offline speech-to-text transcription |
| Argos Translate | Offline neural machine translation |
| OpenCV | Video processing and upscaling |
| MoviePy | Audio/video editing and mixing |
| gTTS | Text-to-speech voice generation |

---

## 📁 Project Structure

```
AI-Video-Player/
│
├── 📂 backend/
│   ├── app.py                  # Flask server entry point
│   ├── requirements.txt        # Python dependencies
│   ├── transcribe.py           # Whisper STT module
│   ├── translate.py            # Argos translation module
│   ├── upscale.py              # OpenCV upscaling module
│   └── dub.py                  # gTTS + MoviePy dubbing module
│
├── 📂 mobile-app/
│   ├── App.js                  # Root component
│   ├── package.json            # Node dependencies
│   └── android/                # Android build config
│
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Node.js 18+
- Android Studio (for Android emulator or USB debugging)
- Android device or emulator

---

### Backend Setup (AI Server)

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt
```

> ⚠️ **Note:** On first run, the app automatically downloads the **Whisper model** and **Argos Translate language models**. This may take a few minutes depending on your internet speed.

```bash
# Start the Flask server
python app.py
```

The server runs on `http://localhost:5000` by default.

---

### Frontend Setup (Mobile App)

```bash
# Navigate to the mobile app directory
cd mobile-app

# Install Node dependencies
npm install

# Run on Android
npx react-native run-android
```

> Make sure your Android device is connected via USB with Developer Mode enabled, or an emulator is running.

---

## ⚙️ How It Works

1. **Select a video** — pick any local `.mp4` or video file using the document picker
2. **Send to backend** — the mobile app uploads the video to the Flask server
3. **Whisper transcribes** — the audio track is extracted and transcribed to text
4. **Argos translates** — the transcript is translated into the target language
5. **gTTS generates voice** — a dubbed audio track is synthesized from the translation
6. **MoviePy mixes audio** — original audio is preserved at ~30% volume beneath the dubbed track
7. **Processed video returned** — the final video is streamed back to the mobile player

---

## ⚠️ Known Limitations

- Dubbing timing may not perfectly align with on-screen speech for fast dialogue
- Upscaling uses Lanczos interpolation (not a deep learning super-resolution model)
- First run requires an internet connection to download model weights
- Currently Android-only (iOS support not implemented)

---

## 👤 Author

**Yash Prajapati**

[![GitHub](https://img.shields.io/badge/GitHub-YashPrajapati989-181717?style=for-the-badge&logo=github)](https://github.com/YashPrajapati989)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Yash%20Prajapati-0077B5?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/yash-prajapati-2b99392b8)

---

> ⭐ If you found this project interesting, give it a star!
