# 🌾 KrushiMitra: AI-Powered Agricultural Assistant

![Python](https://img.shields.io/badge/Python-3.x-blue?style=flat-square&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![Groq](https://img.shields.io/badge/AI-Groq_API-orange?style=flat-square)

**KrushiMitra** is a bilingual (English and Marathi) full-stack web application designed to bridge the technological accessibility gap for rural Indian farmers. By leveraging advanced Artificial Intelligence (Vision and LLM models) alongside localized data, KrushiMitra provides instantaneous, voice-enabled, and visually-driven crop diagnostics and agronomic advice.

## ✨ Key Features

*   📸 **AI Crop Scanner:** Upload photographs of diseased crops or nutrient deficiencies. The system uses Groq's LLaMA vision models to identify the issue and provides actionable advice, including actual commercial brand names of medicines and precise acre-level dosages.
*   🎙️ **Bilingual Voice Assistant:** Farmers can ask agricultural questions naturally using their voice. The system processes the audio, translates queries, fetches AI-generated solutions, and replies audibly using high-quality Google Cloud Text-to-Speech (gTTS) in fluent Marathi or English.
*   🌦️ **Localized Data Integration:** Structured to handle real-time regional weather forecasts and APMC Mandi market prices to help farmers make data-driven decisions.
*   🌐 **High Accessibility:** Designed specifically for users with limited digital literacy. The voice-first approach eliminates the need to read or type complex scientific terminology.

## 🛠️ Tech Stack

*   **Frontend:** HTML5, CSS3, Vanilla JavaScript
*   **Backend:** Python, FastAPI, Uvicorn
*   **AI & APIs:** Groq API (LLaMA-4 Vision & Text Models), Deep Translator
*   **Audio Processing:** SpeechRecognition, Google TTS (gTTS), PyDub, FFmpeg

## 🚀 Installation & Setup

Follow these steps to run KrushiMitra locally on your machine.

### 1. Clone the Repository
```bash
git clone [https://github.com/riteshjagtap23/krushimitra.git](https://github.com/riteshjagtap23/krushimitra.git)
cd krushimitra
