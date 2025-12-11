# Drishya Sahayak V1

**Drishya Sahayak** (Visual Assistant) is an AI-powered desktop application designed to assist visually impaired users. It combines real-time object detection (YOLOv8) with advanced AI intelligence (Google Gemini 2.5 Flash) to understand and describe the world.

![Drishya Sahayak](https://img.shields.io/badge/Status-Production%20Ready-green)

## ✨ Key Features
- **Intelligent Vision**: Detects objects in real-time and describes scenes in detail.
- **Natural Conversation**: Talk to the assistant naturally. It remembers context and has a personality!
- **Text Reading**: Reads any text, handwriting, or documents instantly using Gemini Vision AI.
- **Useful Tools**: Ask for time, date, weather (`In Kannur...`), or general knowledge.
- **Offline/Online Hybrid**: Fast offline TTS for instant feedback + Powerful Cloud AI for complex tasks.

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/DrishyaSahayak.git
   cd DrishyaSahayak
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Key**
   - Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Create a `.env` file:
     ```env
     GEMINI_API_KEY=your_api_key_here
     ```

4. **Run**
   ```bash
   python main.py
   ```

## 🗣️ Voice Commands

| Command | Action |
|---------|--------|
| **"Describe"** / **"Look around"** | Analyzes the scene deeply and tells you what is in front of you. |
| **"Read text"** / **"Scan this"** | Reads visible text from the camera feed. |
| **"What time is it?"** | Tells the current time. |
| **"What's the weather?"** | Checks local weather forecast. |
| **"Who is [name]?"** | Asks Gemini AI general knowledge questions. |
| **"Stop"** / **"Exit"** | Closes the application. |

## 🛠️ Architecture
- **Core**: Python 3.10+, Tkinter GUI
- **Vision**: YOLOv8 (Objects) + Gemini 2.5 Flash (Scene Understanding/OCR)
- **AI Brain**: Google Gemini 2.5 Flash
- **Voice**: `SpeechRecognition` (STT) + `pyttsx3` (TTS)

## 📄 License
MIT License. Created by Dhyandev.
