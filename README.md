
# 🌱 RYTHU MITHRA (రైతు మిత్ర)
### Your Smart Farming Companion

An AI-powered, voice-first smart farming assistant designed to make agricultural information more accessible to farmers.

## 🎯 Project Objective

To provide farmers with a simple platform for accessing agricultural assistance through AI, voice interaction, image understanding and external information services.

## 🚀 Features

- 🎙️ AI Farming Assistant
- 🌿 Preliminary Crop Disease Analysis
- 🌦️ Weather Updates
- 📈 Agricultural Market Price Information
- 🏛️ Government Scheme Guidance
- 🧪 Fertilizer Guidance
- 🤝 Cooperative Assistance
- 👨‍🌾 Farmer Profile Management
- 🌐 Telugu and English Interface

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| Ollama | Local AI execution |
| Qwen 2.5 3B | Text AI |
| Qwen 2.5 VL 3B | Image understanding |
| Faster Whisper | Speech recognition |
| pyttsx3 | Text-to-speech |
| Open-Meteo | Weather information |
| Requests | API communication |
| JSON | Local profile storage |

## 🧠 AI Implementation

The application integrates pretrained AI models through Ollama.

- Qwen 2.5 3B for text-based assistance.
- Qwen 2.5 VL 3B for image understanding.
- Faster Whisper for speech recognition.

The current application uses pretrained models and does not train a custom crop disease model.

## 🌦️ External Data Sources

- Weather: Open-Meteo API.
- Market prices: Configured mandi API endpoint.
- AI models: Ollama model library.

Market information and AI-generated crop assessments should be independently verified before making farming decisions.

## 💻 Installation

1. Install Python.
2. Install Ollama.
3. Download the required AI models:

   ollama pull qwen2.5:3b

   ollama pull qwen2.5vl:3b

4. Clone this repository:

   git clone https://github.com/KVenkatesh2006/RYTHU-MITHRA.git

5. Enter the project directory:

   cd RYTHU-MITHRA

6. Install dependencies:

   pip install -r requirements.txt

7. Run the application:

   python -m streamlit run app.py

## 🌍 Future Scope

- Android application using Flutter.
- More Indian regional languages.
- Expert-verified crop disease datasets.
- Improved agricultural recommendations.
- Scalable backend and cloud deployment.

## ⚠️ Disclaimer

Crop analysis and agricultural recommendations are AI-generated assistance, not confirmed expert diagnoses. Verify important decisions with qualified agricultural professionals.

## 👨‍💻 Project

**RYTHU MITHRA – Your Smart Farming Companion**

Developed as an AI-powered agricultural assistance project for a hackathon.
