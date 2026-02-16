# AI Smart Video Player

## Setup Instructions

### Backend (AI Server)
1. Navigate to the `backend` directory.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the server:
   ```bash
   python app.py
   ```
   Note: On first run, it will download the Whisper model and Argos translation models.

### Frontend (Mobile App)
1. Navigate to the `mobile-app` directory.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run on Android:
   ```bash
   npx react-native run-android
   ```

## Features
- **Video Playback**: Play local videos.
- **AI Upscaling**: Basic resolution enhancement using Lanczos interpolation.
- **Speech-to-Text**: High-accuracy transcription using OpenAI Whisper.
- **Translation**: Offline translation via Argos Translate.
- **AI Dubbing**: Automated voice generation via gTTS.
- **Audio Mixing**: Preserves original background audio at reduced volume while overlaying dubbed speech.

## Technology Stack
- **Frontend**: React Native, react-native-video, react-native-document-picker.
- **Backend**: Flask, OpenCV, Whisper, Argos Translate, MoviePy.
